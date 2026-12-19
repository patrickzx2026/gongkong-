"""Reproducible UI-only builds based on the verified LPM-10A TX 2.0.9 archive."""
import hashlib
import struct
import zipfile
from pathlib import Path
from check_stock_tx import ROOT, check
NAME = 'LPM-10A_TX_V2.0.9_260907.bin'
HERE = Path(__file__).resolve().parent
def require(ok,msg):
    if not ok: raise ValueError(msg)

BUILD = 1
LINK = 'https://t.me/tlk888'
CREDIT = 'MOD by A.A.Penkovskiy'
CURVE = (4150,4050,3950,3870,3800,3750,3700,3650,3600,3450)
RANGES = ((0x59A6,0x59AA), (0x59CC,0x59CE), (0x7A7A,0x7AAA),
          (0x874A,0x8804), (0x88F4,0x890C), (0x8918,0x8954),
          (0x8844,0x8846), (0x884A,0x884C), (0x8850,0x8852),
          (0x8858,0x885A), (0x8876,0x8878), (0x88A4,0x88A6), (0x88BA,0x88C6))


def version(n):
    require(1 <= n <= 999, 'Invalid build number')
    return f'2.0.9-aap-{n:03d}'


def stock():
    with zipfile.ZipFile(ROOT / 'LPM-10A_Firmware_V2.0.9.zip') as archive:
        member, = [k for k in archive.namelist() if Path(k).name == NAME]
        data = archive.read(member)
    check('2.0.9', data)
    return data


def hw(*ops):
    return struct.pack('<' + 'H'*len(ops), *ops)


def relative(op, p, dest):
    distance = dest - ((p+4) & ~3)
    require(0 <= distance <= 1020 and distance % 4 == 0, 'Invalid literal')
    return hw(op | distance//4)


def branch(p, dest, op=0xE000):
    d = dest-p-4
    lim = 2048 if op == 0xE000 else 256
    require(-lim <= d < lim and not d%2, 'Invalid branch')
    return hw(op | ((d//2) & (lim-1)))


def blit(p, text, s, x, y):
    # Short forward Thumb BL to the stock ASCII renderer. Its last two
    # parameters occupy the existing outgoing argument area on the stack.
    d = 0xE7A8 - (p + 14 + 4)
    w = 8*len(s)
    require(0 <= d < 0x400000 and d%2 == 0 and x+w <= 240, 'Bad text call')
    return (relative(0xA000, p, text) + hw(0x9001, 0x2310, 0x9300, 0x2200|w,
            0x2100|y, 0x2000|x, 0xF000|(d >> 12), 0xF800|((d >> 1)&2047)))


def build(n=BUILD):
    source = stock()
    b = bytearray(source)
    def put(p, end, value):
        require(len(value) == end-p, f'Unexpected size at {p:#x}')
        b[p:end] = value
    def string(p, end, text):
        put(p, end, (text.encode('ascii')+b'\0').ljust(end-p, b'\0'))
    # PN 2.35 thresholds, independently implemented inside the stock lookup.
    # r5 millivolts -> r4 percent. Original debounce resumes at 0x7AAA.
    put(0x7A7A,0x7A90,
        relative(0xA100,0x7A7A,0x7A90) + hw(0x2464,0x8808,0x4285) +
        branch(0x7A82,0x7AAA,0xDA00) + hw(0x3102,0x3C0A) +
        branch(0x7A88,0x7A7E,0xD100) + branch(0x7A8A,0x7AAA) + hw(0xBF00,0xBF00))
    put(0x7A90,0x7AA4,struct.pack('<10H', *CURVE))
    put(0x7AA4,0x7AAA,hw(0xBF00,0xBF00,0xBF00))
    # Keep stock percent/10, red draw path, charge colour and blink phase.
    # Do not subtract two bars from a single bar at 10% while charging.
    put(0x59A6,0x59AA,branch(0x59A6,0x59C0,0xD800)+branch(0x59A8,0x59B6))
    put(0x59CC,0x59CE,hw(0x2E01))
    # Keep the loader's header and the system identity. Display a build label
    # directly, avoiding the stock 20-byte version formatting buffer.
    ver = version(n)
    rows = [(0x87C4,'Firmware:'+ver,130), (0x87DC,'Hardware:V2.1.0',149),
            (0x87EC,'Model:LPM-10A',167)]
    require(source[0x892C:0x8933] == b'V2.1.0\0' and source[0x8940:0x8948] == b'LPM-10A\0',
            'Unexpected model or hardware text')
    for p, addr, s, y in ((0x874A,0x8918,LINK,185),(0x875C,0x88F4,CREDIT,204)):
        put(p,p+18,blit(p,addr,s,120-4*len(s),y))
    put(0x876E,0x8778,relative(0x4800,0x876E,0x890C)+source[0x8760:0x8766]+
        branch(0x8776,0x8822,0xD100))
    put(0x8778,0x878A,blit(0x8778,0x8910,'About',17,64))
    for i, (addr, text, y) in enumerate(rows):
        p = 0x878A + 18*i
        put(p,p+18,blit(p,addr,text,120-4*len(text),y))
        string(addr, (0x87DC,0x87EC,0x8804)[i], text)
    put(0x87C0,0x87C4,branch(0x87C0,0x8804)+hw(0xBF00))
    string(0x88F4,0x890C,CREDIT)
    string(0x8918,0x892C,LINK)
    string(0x892C,0x893C,ver)
    string(0x893C,0x8944,'V2.1.0')
    string(0x8944,0x8954,'LPM-10A')
    # Chinese labels remain localized. Only the vendor footer bitmap is skipped.
    put(0x8844,0x8846,hw(0x2028))
    put(0x8850,0x8852,hw(0x2200 | (len(ver)*8)))
    put(0x8858,0x885A,hw(0x2060))
    for p, addr in ((0x884A,0x892C),(0x8876,0x893C),(0x88A4,0x8944)):
        put(p,p+2,relative(0xA000,p,addr))
    put(0x88BA,0x88C6,hw(*([0xBF00]*6)))
    verify(source, b)
    return bytes(b)


def verify(source, b):
    check('2.0.9',source)
    require(len(b)==len(source) and b[:4096]==source[:4096], 'Changed container')
    require(all(any(lo<=i<hi for lo,hi in RANGES) for i,(a,c) in
                enumerate(zip(b,source)) if a!=c), 'Unexpected change')


def digest(b):
    return hashlib.sha256(b).hexdigest()
