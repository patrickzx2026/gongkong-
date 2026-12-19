"""Render the LPM-10A display in Unicorn. PNG/JSON output only."""
from pathlib import Path
import hashlib
import json
import struct
import sys
from collections import Counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'libs'))
import unicorn as u
from unicorn.arm_const import UC_ARM_REG_SP, UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_R0
from PIL import Image, ImageChops
from aap209 import stock
def load_stock(v):
    assert v=="2.0.9"
    return stock()
from check_stock_tx import BASELINES

APP, RAM = 0x0800A000, 0x20000000
BIAS = APP - 4096
COMMAND, DATA = 0x60000000, 0x60020000
WIDTH, HEIGHT = 240, 320
LABEL = 0x8920  # BIN offset, referenced by ADR r1 at 0x8786
OLD, NEW = b"Software:%s\0", b"Firmware:%s\0"
OUT = HERE / "about-209"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def variant(original):
    require(len(OLD) == len(NEW) and original[LABEL:LABEL+len(OLD)] == OLD,
            "Unexpected About label")
    adr = struct.unpack_from("<H", original, 0x8786)[0]
    require(adr >> 8 == 0xA1 and (0x878A & ~3) + 4*(adr & 255) == LABEL,
            "About format reference mismatch")
    test = original[:LABEL] + NEW + original[LABEL+len(OLD):]
    require(test[:LABEL] == original[:LABEL] and test[LABEL+8:] == original[LABEL+8:],
            "Unexpected change outside the label")
    return test


def rgb(v):
    return (((v >> 11)*255+15)//31, (((v >> 5) & 63)*255+31)//63, ((v & 31)*255+15)//31)


class LCD:
    """RGB565 display model. Observe the firmware's writes to the emulated LCD bus."""
    def __init__(self):
        self.pixels = [0] * (WIDTH * HEIGHT)
        self.command = None
        self.x, self.y = 0, 0
        self.writes = self.clipped = 0
        self.cmds = Counter()

    def write(self, uc, access, addr, size, value, user):
        require(size == 2, "Unexpected bus transfer width")
        if addr == COMMAND:
            require(value in (0x2A, 0x2B, 0x2C), f"Unknown LCD command {value:#x}")
            self.command = value
            self.cmds[value] += 1
            self.high = None
        elif self.command in (0x2A, 0x2B):
            if self.high is None:
                self.high = value
            else:
                pos = (self.high << 8) | value
                if self.command == 0x2A:
                    self.x = pos
                else:
                    self.y = pos
                self.high = None
        elif self.command == 0x2C:
            if self.x < WIDTH and self.y < HEIGHT:
                self.pixels[self.y * WIDTH + self.x] = value
            else:
                self.clipped += 1
            self.writes += 1
            self.x += 1
            if self.x == WIDTH:
                self.x = 0
                self.y += 1
        else:
            raise ValueError("No cursor set")

    def image(self):
        im = Image.new("RGB", (WIDTH, HEIGHT))
        im.putdata([rgb(v) for v in self.pixels])
        return im


def render(data, language, scene=None, *, battery=None, custom_about=False):
    # Execute C startup, then inject two GUI queue messages as in PN's scene model.
    # No host paths for peripherals. All addresses below belong to Unicorn.
    cpu = u.Uc(u.UC_ARCH_ARM, u.UC_MODE_THUMB | u.UC_MODE_MCLASS)
    cpu.mem_map(APP, (len(data)-4096+4095) & ~4095, u.UC_PROT_READ | u.UC_PROT_EXEC)
    cpu.mem_write(APP, data[4096:])
    cpu.mem_map(RAM, 0x20000, u.UC_PROT_READ | u.UC_PROT_WRITE)
    cpu.reg_write(UC_ARM_REG_SP, struct.unpack_from("<I", data, 4096)[0])
    lcd = LCD()
    strings = []
    seen = Counter()

    def run(start, end):
        try:
            cpu.emu_start((BIAS + start) | 1, BIAS + end, timeout=10000000)
        except Exception as exc:
            raise RuntimeError(f"Fault at {cpu.reg_read(UC_ARM_REG_PC):#x}") from exc
        require(cpu.reg_read(UC_ARM_REG_PC) == BIAS + end, "Instruction limit reached")

    run(0x1198, 0x12FD4)
    require(cpu.mem_read(0x200000E8 + 13*4, 4) != bytes(4), "Missing icon table")
    for port in (COMMAND, DATA):
        cpu.mem_map(port, 4096, u.UC_PROT_WRITE)
        cpu.hook_add(u.UC_HOOK_MEM_WRITE, lcd.write, begin=port, end=port+1)
    cpu.mem_write(0x20002F24, struct.pack("<HH3xBBB", WIDTH, HEIGHT, 0x2C, 0x2A, 0x2B))
    cpu.mem_write(0x20000190, struct.pack("<HH", 0xFFFF, 0))
    cpu.mem_write(0x20002C48 + 0xA5, bytes([language]))
    cpu.mem_write(0x20000140, bytes([11, 0, 0, 1]))
    cpu.mem_write(0x20000041, bytes([255]))
    # Only scheduler / log services and synthetic battery input are stubbed.
    stubs = {0x13AE4: 0, 0x13B08: 0, 0x139E0: 0, 0x13ED0: 1,
             0xA358: 0, 0x7A70: 80, 0x7BC8: 0, 0x7BA8: 3900}
    if battery is not None:
        mv, charger, blink = battery
        del stubs[0x7A70]  # exercise real voltage-to-percent conversion
        stubs[0x7BA8] = mv
        stubs[0x7BC8] = charger
        cpu.mem_write(0x20000040, bytes([blink]))

    if hasattr(scene,'hw'):scene.hw['input']=stubs
    def observe(uc, ip, size, user):
        off = ip - BIAS
        seen[off] += 1
        if off in stubs:
            uc.reg_write(UC_ARM_REG_R0, stubs[off])
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
        elif off == 0xE7A8:
            sp = uc.reg_read(UC_ARM_REG_SP)
            p = struct.unpack("<I", uc.mem_read(sp + 4, 4))[0]
            strings.append(bytes(uc.mem_read(p, 48)).split(b"\0")[0].decode("ascii"))

    for off in (*stubs, 0xE7A8, 0x8708, 0x8786, 0xE494):
        cpu.hook_add(u.UC_HOOK_CODE, observe, begin=BIAS+off, end=BIAS+off)
    def dispatch(mid, payload=0):
        sp = 0x20010858 - 24
        cpu.reg_write(UC_ARM_REG_SP, sp)
        cpu.mem_write(sp, struct.pack("<6I", 0, 0, mid, payload, 0, 0))
        run(0x66C4, 0x6962)
        require(cpu.reg_read(UC_ARM_REG_SP) == sp, "Unbalanced dispatch stack")
    if scene is None:
        dispatch(0x36)
        dispatch(0x34)
        require(seen[0x8708] == 1 and seen[0xE494] and lcd.writes > WIDTH * HEIGHT,
                "About rendering was incomplete")
        if not custom_about:
            require(seen[0x8786] == int(language == 1), "Wrong language branch")
    else:
        if hasattr(scene,"hw"): scene.lcd=lcd
        scene(cpu, run, dispatch)
        require(lcd.writes > WIDTH * HEIGHT, "Scene rendering incomplete")
    require(not lcd.clipped and len(set(lcd.cmds.values())) == 1,
            "Clipped pixels or unbalanced LCD commands")
    return lcd.image(), dict(text=strings, writes=lcd.writes, clipped=lcd.clipped,
                             ascii_glyphs=seen[0xE494], commands=dict(lcd.cmds))
