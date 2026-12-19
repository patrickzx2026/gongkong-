"""Verify the bundled AAP artwork or regenerate it after changing icons010.py."""
import argparse, struct, sys
from pathlib import Path
src=Path(__file__).resolve().parents[1]/"src/tx"
sys.path.insert(0,str(src))
from icons010 import encode,unpack
parser=argparse.ArgumentParser()
parser.add_argument("--write",action="store_true",help="Replace atlas010.h intentionally")
args=parser.parse_args()
names=['SCAN','Cable Test','FLASH','Length','Cable Diag','POE','PoE Scope','SPEED',
       'Link Monitor','Link Quality','System','System Info','Settings','AAP Settings']
# QC Test is drawn by the firmware. No factory icon bytes are stored in the atlas.
buf=bytearray()
for i,name in enumerate(names):
    data=encode(name,64 if i<11 else 48)
    unpack(data,0x31a7)
    buf+=struct.pack("<H",len(data))+data
h=src/'atlas010.h'
text='static const B art[]={'+','.join(map(str,buf))+'};\n'
if args.write:
    h.write_text(text,'ascii',newline='\n')
if h.read_text('ascii').strip()!=text.strip():
    raise SystemExit("Atlas differs. Review the artwork and dependency versions before --write.")
print(len(names),"icons,",len(buf),"bytes")
