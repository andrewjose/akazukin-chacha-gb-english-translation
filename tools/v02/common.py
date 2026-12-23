"""Shared helpers for the v0.2 patch of the v0.1 ROM. Paths are relative to the repo, so this runs anywhere
(needs Python 3 + Pillow and the DejaVu fonts; no ROM other than the v0.1 build, no rgbds, no network)."""
import os,sys,types,json,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); TOOL=os.path.dirname(HERE)
sys.dont_write_bytecode=True
sys.path[:0]=[os.path.join(TOOL,'engine'),os.path.join(TOOL,'ui'),os.path.join(TOOL,'common')]
from lz import compress
from lz2 import decompress
import ptext,sfx_art
V01_MD5='ecf356b1e722b5ee32e5b3860153eb3a'

def off(b,a): return a if a<0x4000 else b*0x4000+a-0x4000

class Patch:
    """every write goes through here: it asserts the old bytes and records the range"""
    def __init__(s,v01):
        assert hashlib.md5(v01).hexdigest()==V01_MD5,'input is not the v0.1 ROM (md5 %s expected)'%V01_MD5
        s.v01=bytes(v01); s.rom=bytearray(v01); s.ranges=[]
    def write(s,o,data,label,expect=None):
        data=bytes(data)
        if expect is not None:
            assert bytes(s.rom[o:o+len(expect)])==bytes(expect),'%s: unexpected bytes at %06X: %s'%(label,o,s.rom[o:o+len(expect)].hex())
        for a,n,l in s.ranges:
            assert o+len(data)<=a or o>=a+n,'%s overlaps %s'%(label,l)
        s.rom[o:o+len(data)]=data; s.ranges.append((o,len(data),label))

class Picture:
    """ending picture: record in bank 0B (bank, len, src, commands), LZ tile stream loaded at $8900, tilemap(s)
    of 6 rows x 20 cols blitted at screen row 6. img = composed pixels (colour 0-3, None = tile outside stream)."""
    def __init__(s,p,rec_addr,which=0):
        s.p=p; r=p.v01; ro=off(0xB,rec_addr)
        s.bank=r[ro]; s.len=r[ro+1]|r[ro+2]<<8; s.src=r[ro+3]|r[ro+4]<<8; s.off=off(s.bank,s.src)
        s.data,s.slot=decompress(r,s.off,s.len,bytes(0x900))
        ptr,s.tmap=sfx_art.record_tilemaps(r,ro)[which]
        s.tmap_off=off(s.bank,ptr)+2; s.map0=[row[:] for row in s.tmap]
        s.img=sfx_art.compose(s.data,s.tmap)
    def set_cell(s,row,col,tile):
        """change the tilemap (call save() to write); repaints that cell of img from the tile's current data"""
        s.tmap[row][col]=tile
        one=sfx_art.compose(s.data,[[tile]])
        for y in range(8): s.img[row*8+y][col*8:col*8+8]=one[y]
    def retile(s):
        """write img back into the tile data. A tile used by several cells must end up identical in all of them."""
        want={}
        for r,row in enumerate(s.tmap):
            for c,t in enumerate(row):
                k=t-0x90
                if not 0<=k<len(s.data)//16: continue
                b=bytearray()
                for y in range(8):
                    lo=hi=0
                    for x in range(8):
                        v=s.img[r*8+y][c*8+x]; lo|=(v&1)<<(7-x); hi|=((v>>1)&1)<<(7-x)
                    b+=bytes([lo,hi])
                want.setdefault(k,set()).add(bytes(b))
        d=bytearray(s.data)
        for k,v in want.items():
            assert len(v)==1,'tile %02X is shared and was edited differently in different cells'%(k+0x90)
            d[k*16:k*16+16]=v.pop()
        return bytes(d)
    def save(s,label):
        new=s.retile(); lz=compress(new)
        assert decompress(lz,0,len(new),bytes(0x900))[0]==new
        assert len(lz)<=s.slot,'%s: %d bytes > slot %d'%(label,len(lz),s.slot)
        s.p.write(s.off,lz,label+' tiles')
        for r,(a,b) in enumerate(zip(s.map0,s.tmap)):
            for c,(x,y) in enumerate(zip(a,b)):
                if x!=y: s.p.write(s.tmap_off+r*len(a)+c,[y],'%s tilemap %d,%d'%(label,r,c),[x])
        print('  %s: %d of %d bytes'%(label,len(lz),s.slot))

def text(img,s,x0,y0,bold,col=3):
    px,W=ptext.render(s,bold=bold)
    for y in range(8):
        for x in range(W):
            if px[y][x]: img[y0+y][x0+x]=col
    return W

# ---------------------------------------------------------------- dialogue (same layout/encoder as the v0.1 build)
def _build():
    f=os.path.join(TOOL,'engine','build.py')
    src=open(f,encoding='utf-8').read().rstrip(); assert src.endswith('main()')
    m=types.ModuleType('build'); m.__file__=f
    sys.modules.setdefault('asm',types.ModuleType('asm'))      # assembler wrapper is not needed here
    exec(compile(src[:-len('main()')],f,'exec'),m.__dict__)
    m.WID=_widths()
    return m
def _widths():
    """glyph advances, computed from the hand-drawn font (same rule as tools/engine/make_font.py)"""
    import fontdef
    codes={chr(c):c for c in range(0x20,0x7F)}; codes.update(fontdef.SPECIAL_CODES); inv={v:k for k,v in codes.items()}
    return bytes(fontdef.G[inv[c]][1] if c in inv else 0 for c in range(0x20,0x83))

class Dialogue:
    BT=0x4000+0x559*2
    def __init__(s,p):
        s.p=p; B=s.B=_build()
        s.tr={x['id']:x['en'] for x in json.load(open(os.path.join(os.path.dirname(TOOL),'translation','en.json'),encoding='utf-8'))}
        e0=B.Enc({'nick':0,'item':0,'name':0}); w={}
        for i in s.tr:
            k=i.split('_')[0]                      # the id prefix is the string table's block
            if k in ('nick','item','name'):
                w.setdefault(k,[]).append(sum(B.cw(e[1]) if e[0]=='ch' else B.cw(32) if e[0]=='sp' else 0
                                                       for e in e0.parse(s.tr[i],i)))
        s.enc=B.Enc({k:max(v) for k,v in w.items()})
    def where(s,sid,rom=None):
        rom=rom or s.p.v01; n=int(sid[4:],16); t=off(0x10,0x4000)+2*n
        a=rom[t]|rom[t+1]<<8; b=rom[off(0x10,s.BT)+n]
        return b,a,off(b,a)
    def encode(s,sid,en):
        rep=[]; L=s.B.Layout(s.enc,lambda a:None,sid)
        it,r=s.B.layout_string(sid,en,L,rep)
        assert not r['overflow'] and not r['splits'] and not r['hyph'],(sid,r)
        return bytes(it),[[row['text'] for row in pg] for pg in r['pages']]
    def replace(s,sid,en,reloc=None):
        """in place when the new bytes fit the old ones, else at reloc=(bank,addr) free space"""
        old,_=s.encode(sid,s.tr[sid]) if '<CALL' not in s.tr[sid] else (None,None)
        new,pages=s.encode(sid,en); b,a,o=s.where(sid)
        if old is not None:
            assert s.p.v01[o:o+len(old)]==old,'%s: encoder does not reproduce the v0.1 bytes'%sid
        if reloc is None:
            assert old is not None and len(new)<=len(old),(sid,len(new))
            s.p.write(o,new,sid)
        else:
            b,a=reloc; o=off(b,a); n=int(sid[4:],16); t=off(0x10,0x4000)+2*n
            s.p.write(o,new,sid+' (moved)',b'\xff'*len(new))
            s.p.write(t,[a&0xFF,a>>8],sid+' pointer'); s.p.write(off(0x10,s.BT)+n,[b],sid+' bank')
        print('  %s: %s'%(sid,pages))
