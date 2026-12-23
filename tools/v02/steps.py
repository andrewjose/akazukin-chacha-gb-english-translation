"""The v0.2 changes (all but the shaking scene). Each step: f(patch)."""
from common import *

def spells(p):
    """G4 + G5: the two hidden Diary Spells, 12 values each = indexes into the table at 00:22A3"""
    p.write(0x21CC,bytes.fromhex('12040211 04130C00 19043838'),
            'spell SECRETMAZE!!')
    p.write(0x21F2,bytes.fromhex('110403070008110C00060802'),'spell REDHAIRMAGIC')

HINT="<FACE:2B>Rumor has it<PAUSE> there's a SECRET MAZE!! under the school...<WAIT><FACE:1B> I wonder if it's true?<WAIT><END>"
ALONE="<FACE:23>Pfft! It's just <NAMEC8D3>! Then <NICK2> can handle it all alone<HEART><WAIT><END>"
DEARME="<FACE:08>Oh my, my!<PAUSE> Dear me!<HEART><WAIT><END>"   # was CALL dlg_1DD (ends in NL) + heart
def dialogue(p):
    d=Dialogue(p)
    d.replace('dlg_15C',HINT)
    d.replace('dlg_3C1',ALONE)
    d.replace('dlg_1BD',DEARME,reloc=(0x14,0x6000))

def banner(p):
    """G3: party banner (stream 0E:7A2F, record 0B:7ED6). Lettering between the hearts, frame and hearts kept."""
    P=Picture(p,0x7ED6)
    assert ptext.width('Great Work Party!',False)==73
    for y in range(8):
        for x in range(65,144): P.img[y][x]=0
    text(P.img,'Great Work Party!',68,0,False)
    P.save('party banner')

def laughter(p):
    """G2: laughter (stream 0D:6E18, record 0B:7E61): "ha-ha" tile AF -> "HA", the long "Haaa" -> "Haa!" """
    P=Picture(p,0x7E61)
    HA=['X.X..X..','X.X.X.X.','X.X.X.X.','XXX.XXX.','X.X.X.X.','X.X.X.X.','X.X.X.X.','........']
    cells=[(r,c) for r,row in enumerate(P.tmap) for c,t in enumerate(row) if t==0xAF]
    assert cells==[(1,16),(1,17),(1,18),(1,19)]
    for r,c in cells:
        for y in range(8):
            for x in range(8): P.img[r*8+y][c*8+x]=3 if HA[y][x]=='X' else 0
    for y in range(8,19):                  # old kana: x 62..83 only; the hair starts at x 85
        for x in range(62,84):
            if P.img[y][x] is not None: P.img[y][x]=0
    assert text(P.img,'Haa!',64,9,True)==20
    P.save('laughter')

def logo(p):
    """title logo tiles (19:7B70, 16x3 tiles): move "Akazukin" 2 px left so its fill ends at screen x 79
    (the SGB colour boundary is x 80). Pure pixel shift, no font needed."""
    o=off(0x19,0x7B70); b=p.v01[o:o+768]
    img=[[0]*128 for _ in range(24)]
    for t in range(48):
        for y in range(8):
            lo,hi=b[t*16+2*y],b[t*16+2*y+1]
            for x in range(8): img[(t//16)*8+y][(t%16)*8+x]=((lo>>(7-x))&1)|(((hi>>(7-x))&1)<<1)
    fill=lambda c:[x for x in range(128) if any(img[y][x]==c for y in range(24))]
    assert (min(fill(2)),max(fill(2)),min(fill(1)))==(3,65,73)
    assert not any(img[y][x] for y in range(24) for x in (0,1,70,71))
    for y in range(24): img[y][:71]=img[y][2:71]+[0,0]
    assert max(fill(2))==63
    out=bytearray()
    for t in range(48):
        for y in range(8):
            lo=hi=0
            for x in range(8):
                v=img[(t//16)*8+y][(t%16)*8+x]; lo|=(v&1)<<(7-x); hi|=((v>>1)&1)<<(7-x)
            out+=bytes([lo,hi])
    p.write(o,out,'title logo',b)

STEPS=[spells,dialogue,banner,laughter,logo]
