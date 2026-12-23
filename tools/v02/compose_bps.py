#!/usr/bin/env python3
"""Make the JP -> v0.2 BPS without the Japanese ROM.
  python3 -I compose_bps.py V01.bps V01.gb NEW.gb OUT.bps
Every byte of the v0.1 target is described by the v0.1 BPS as either a literal or "source byte k". A byte of the
new ROM keeps "source byte k" only where it equals the v0.1 byte (which IS that source byte); everything else is
written as a literal. So the new patch turns the same source (same size and CRC32 in the footer) into NEW.gb."""
import sys,zlib,random

def rd(p,i):
    d=0;s=1
    while True:
        x=p[i]; i+=1; d+=(x&0x7f)*s
        if x&0x80: return d,i
        s<<=7; d+=s
def num(n):
    out=bytearray()
    while True:
        x=n&0x7f; n>>=7
        if n==0: out.append(0x80|x); return bytes(out)
        out.append(x); n-=1

def parse(p):
    """-> source size, per target byte provenance: ('s',k) or ('l',value)"""
    assert p[:4]==b'BPS1' and zlib.crc32(p[:-4])==int.from_bytes(p[-4:],'little')
    ss,i=rd(p,4); ts,i=rd(p,i); ml,i=rd(p,i); i+=ml
    out=[]; sr=tr=0
    while i<len(p)-12:
        d,i=rd(p,i); c=d&3; n=(d>>2)+1
        if c==0: out+=[('s',k) for k in range(len(out),len(out)+n)]
        elif c==1: out+=[('l',b) for b in p[i:i+n]]; i+=n
        else:
            v,i=rd(p,i); v=-(v>>1) if v&1 else v>>1
            if c==2: sr+=v; out+=[('s',k) for k in range(sr,sr+n)]; sr+=n
            else:
                tr+=v
                for _ in range(n): out.append(out[tr]); tr+=1
    assert len(out)==ts
    return ss,out

def apply(p,src):
    """independent straightforward BPS apply (used to check the result)"""
    ss,i=rd(p,4); ts,i=rd(p,i); ml,i=rd(p,i); i+=ml
    assert ss==len(src); out=bytearray(); sr=tr=0
    while i<len(p)-12:
        d,i=rd(p,i); c=d&3; n=(d>>2)+1
        if c==0: out+=src[len(out):len(out)+n]
        elif c==1: out+=p[i:i+n]; i+=n
        else:
            v,i=rd(p,i); v=-(v>>1) if v&1 else v>>1
            if c==2: sr+=v; out+=src[sr:sr+n]; sr+=n
            else:
                tr+=v
                for _ in range(n): out.append(out[tr]); tr+=1
    assert len(out)==ts
    return bytes(out)

def actions(p):
    """(kind, out_start, length, source_or_target_offset) per action of a BPS"""
    ss,i=rd(p,4); ts,i=rd(p,i); ml,i=rd(p,i); i+=ml
    o=0; sr=tr=0
    while i<len(p)-12:
        d,i=rd(p,i); c=d&3; n=(d>>2)+1
        if c==0: yield 0,o,n,o
        elif c==1: yield 1,o,n,i; i+=n
        else:
            v,i=rd(p,i); v=-(v>>1) if v&1 else v>>1
            if c==2: sr+=v; yield 2,o,n,sr; sr+=n
            else: tr+=v; yield 3,o,n,tr; tr+=n
        o+=n

def main():
    old=open(sys.argv[1],'rb').read(); v1=open(sys.argv[2],'rb').read(); new=open(sys.argv[3],'rb').read()
    assert zlib.crc32(v1)==int.from_bytes(old[-8:-4],'little'),'V01.gb does not match the v0.1 BPS'
    assert len(v1)==len(new)
    ss,prov=parse(old); n=len(new)
    body=bytearray(b'BPS1'+num(ss)+num(n)+num(0))
    lit=bytearray(); st=dict(sr=0,tr=0)
    def flush():
        if lit: body.extend(num(((len(lit)-1)<<2)|1)+lit); lit.clear()
    def emit(kind,o,m,x):
        flush()
        if kind==0: body.extend(num((m-1)<<2)); return
        key='sr' if kind==2 else 'tr'; d=x-st[key]
        body.extend(num(((m-1)<<2)|kind)+num((abs(d)<<1)|(d<0))); st[key]=x+m
    # keep every v0.1 action; only the bytes it would now get wrong become literals
    for kind,o,m,x in actions(old):
        if kind==1: lit.extend(new[o:o+m]); continue
        good=lambda k: (new[o+k]==new[x+k]) if kind==3 else (new[o+k]==v1[o+k])
        k=0
        while k<m:
            if not good(k): lit.append(new[o+k]); k+=1; continue
            j=k+1
            while j<m and good(j): j+=1
            if j-k<4 and m>=4: lit.extend(new[o+k:o+j])
            else: emit(kind,o+k,j-k,x+k)
            k=j
    flush()
    body+=old[-12:-8]+zlib.crc32(new).to_bytes(4,'little')
    body+=zlib.crc32(body).to_bytes(4,'little')
    open(sys.argv[4],'wb').write(body)
    # ---- checks: every byte the new patch takes from the source is a source byte whose value the v0.1 patch fixes
    ss2,prov2=parse(bytes(body))
    assert ss2==ss
    for k,(kind,v) in enumerate(prov2):
        if kind=='l': assert v==new[k],k
    # apply to two pseudo sources: source bytes known from the v0.1 patch, all other bytes random
    known={}
    for k,(kind,v) in enumerate(prov):
        if kind=='s': assert known.setdefault(v,v1[k])==v1[k]
    for k,(kind,v) in enumerate(prov2):
        if kind=='s': assert known.get(v)==new[k],'byte %06X reads an unknown source byte'%k
    for seed in (1,2):
        r=random.Random(seed); src=bytearray(r.randrange(256) for _ in range(ss))
        for k,v in known.items(): src[k]=v
        assert apply(bytes(body),bytes(src))==new
    print('wrote %s: %d bytes, source CRC32 %08X, target CRC32 %08X; every source byte used is known'%(sys.argv[4],len(body),
          int.from_bytes(old[-12:-8],'little'),zlib.crc32(new)))
main()
