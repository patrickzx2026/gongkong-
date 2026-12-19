"""Offline read-only check of the three local LPM-10A TX archives. No device I/O."""
import hashlib
import struct
import zipfile
from pathlib import Path

import os
ROOT = Path(os.environ['AAP_INPUTS'])
# Local baseline hashes identify these copies, not a manufacturer signature.
BASELINES = {
    "2.0.3": "6d15abcc73944ab43571c4cdd00addd571feb558652afdb56f72830682037375",
    "2.0.7": "29081ccbbd929a884c7c81fb309aa2894ce2ab84e061918538b3ead8e632940b",
    "2.0.9": "4093fdb067257f6d5b58c209ee72ef71519e1202862643cd11b23222215814e6",
}


def check(version, data):
    offset, size, last = struct.unpack_from("<III", data, 32)
    if offset != 4096 or last != offset + size - 1 or last >= len(data) or size < 8:
        raise ValueError("Invalid image boundaries")
    name = data[:32].split(b"\0", 1)[0]
    if not name.startswith(f"APP_LPM-10A_V{version}_".encode()):
        raise ValueError("Unexpected target or version")
    payload = data[offset:last + 1]
    sp, reset = struct.unpack_from("<II", payload)
    if not (0x20000000 < sp < 0x20040000 and sp % 8 == 0 and reset == 0x0800A34D):
        raise ValueError("Unexpected vectors")
    header = struct.pack("<32sIII", name, 4096, len(payload), 4095 + len(payload))
    rebuilt = header.ljust(4096, b"\0") + payload
    rebuilt = rebuilt.ljust((len(rebuilt) + 4095) // 4096 * 4096, b"\0")
    if rebuilt != data:
        raise ValueError("Rebuilt stock file differs")
    if hashlib.sha256(rebuilt).hexdigest() != BASELINES[version]:
        raise ValueError("Does not match local stock baseline")
    return len(payload)
