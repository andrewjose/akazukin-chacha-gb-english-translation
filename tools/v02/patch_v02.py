#!/usr/bin/env python3
"""Build v0.2 from the v0.1 ROM.   python3 -I patch_v02.py V01.gb OUT.gb
Runs the steps in steps.py, then steps_extra.py if it exists (a module with its own STEPS list: put further
fixes such as G1, the shaking scene, there), fixes the header + global checksums, and checks that nothing
outside the declared ranges changed. With --none it applies no step and reproduces v0.1 byte for byte."""
import os,sys,hashlib,zlib
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import common,steps

def checksums(rom):
    c=0
    for i in range(0x134,0x14D): c=(c-rom[i]-1)&0xFF
    rom[0x14D]=c; g=(sum(rom)-rom[0x14E]-rom[0x14F])&0xFFFF; rom[0x14E]=g>>8; rom[0x14F]=g&0xFF

def main():
    args=[a for a in sys.argv[1:] if a!='--none']
    inp,out=args
    p=common.Patch(open(inp,'rb').read())
    S=[] if '--none' in sys.argv else list(steps.STEPS)
    if S and os.path.exists(os.path.join(common.HERE,'steps_extra.py')):
        import steps_extra; S+=steps_extra.STEPS
    for f in S: print(f.__name__); f(p)
    checksums(p.rom)
    allowed=set(range(0x14D,0x150))
    for o,n,l in p.ranges: allowed.update(range(o,o+n))
    diff=[i for i in range(len(p.rom)) if p.rom[i]!=p.v01[i]]
    assert set(diff)<=allowed
    open(out,'wb').write(p.rom)
    for o,n,l in sorted(p.ranges): print('  %06X-%06X (%02X:%04X) %s'%(o,o+n-1,o//0x4000,o if o<0x4000 else 0x4000+o%0x4000,l))
    print('%d bytes differ from v0.1; CRC32 %08X MD5 %s'%(len(diff),zlib.crc32(p.rom),hashlib.md5(p.rom).hexdigest()))
main()
