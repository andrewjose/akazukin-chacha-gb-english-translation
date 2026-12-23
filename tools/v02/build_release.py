#!/usr/bin/env python3
"""v0.1 ROM + v0.1 BPS -> v0.2 ROM + BPS.
usage: python3 -I tools/v02/build_release.py --rom chacha_en.gb --bps chacha_en.bps [--out build/v02]
--rom and --bps are the two outputs of the repo's build.py (v0.1). Checks the result's MD5."""
import argparse,hashlib,os,subprocess,sys
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(os.path.dirname(HERE))
V02_MD5='2746852267fe4c56f57811e3a5b28286'
ap=argparse.ArgumentParser(description=__doc__.split('\n')[0])
ap.add_argument('--rom',required=True); ap.add_argument('--bps',help='v0.1 BPS; without it only the ROM is made')
ap.add_argument('--out',default=os.path.join(REPO,'build','v02'))
a=ap.parse_args(); os.makedirs(a.out,exist_ok=True)
rom=os.path.join(a.out,'chacha_en_v02.gb'); bps=rom[:-3]+'.bps'; py=[sys.executable,'-I']
subprocess.run(py+[os.path.join(HERE,'patch_v02.py'),a.rom,rom],check=True)
h=hashlib.md5(open(rom,'rb').read()).hexdigest()
if h!=V02_MD5: sys.exit('result MD5 %s, expected %s (another DejaVu/FreeType version?)'%(h,V02_MD5))
if a.bps: subprocess.run(py+[os.path.join(HERE,'compose_bps.py'),a.bps,a.rom,rom,bps],check=True)
print('v0.2 ok:',h,rom)
