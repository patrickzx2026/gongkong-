"""Reproduce LPM-10A 2.0.9 measurement screens with synthetic inputs in Unicorn."""
import hashlib
import json
import struct
from collections import deque

from render010 import HERE, BIAS, render, require, load_stock, u, Image, ImageChops

from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                               UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_LR)

OUT = HERE / "measurements-209"
NET = 0x20000298
POE = 0x20002C41
GPIO_A = 0x40010800


class Scene:
    def __init__(self, mode, preview=False, **values):
        self.mode, self.inputs = mode, values
        self.preview = preview
        self.queue = deque()
        self.ptr = 0x20002FF8
        self.results = {}
        self.messages = []

    def reserve(self, size):
        p = self.ptr
        self.ptr += (size + 7) & ~7
        require(size > 0 and self.ptr <= 0x2000EFF8, "Scene allocator exhausted")
        return p

    def intercept(self, cpu, ip, size, user):
        off = ip - BIAS
        a = cpu.reg_read(UC_ARM_REG_R0)
        if off == 0xADDE:
            # Mock the proposed label only in emulated RAM. No change to firmware.
            require(cpu.mem_read(a, 4) == b"END\0", "Unexpected span label")
            if self.preview and cpu.mem_read(POE+3, 1)[0] == 5:
                p = self.reserve(4)
                cpu.mem_write(p, b"A+B\0")
                cpu.reg_write(UC_ARM_REG_R0, p)
            return
        if off == 0xAFFE:
            self.results["displayed_class"] = cpu.reg_read(UC_ARM_REG_R2)
            return
        if off == 0x5654:  # GUI_MSG_SEND, keep the same FIFO order and copy semantics
            src, n = cpu.reg_read(UC_ARM_REG_R1), cpu.reg_read(UC_ARM_REG_R2)
            p = 0
            if src and n:
                p = self.reserve(n)
                cpu.mem_write(p, bytes(cpu.mem_read(src, n)))
            self.queue.append((a, p))
            result = 1
        elif off == 0x137B8:
            result = self.reserve(a)
        elif off == 0x79DC:
            result = self.inputs["adc"][a]
        else:  # transient free and external LED
            result = 0
        cpu.reg_write(UC_ARM_REG_R0, result)
        cpu.reg_write(UC_ARM_REG_PC, cpu.reg_read(UC_ARM_REG_LR))

    def __call__(self, cpu, run, dispatch):
        def write(p, fmt, *values):
            cpu.mem_write(p, struct.pack("<" + fmt, *values))

        def post(mid):
            self.queue.append((mid, 0))
            while self.queue:
                m, p = self.queue.popleft()
                self.messages.append(m)
                require(len(self.messages) <= 128, "Unexpected GUI message loop")
                dispatch(m, p)

        def call(offset):
            sp = 0x20010858 - 24
            cpu.reg_write(UC_ARM_REG_SP, sp)
            cpu.reg_write(UC_ARM_REG_LR, (BIAS + 0x1198) | 1)
            run(offset, 0x1198)
            require(cpu.reg_read(UC_ARM_REG_SP) == sp, "Bad return from measurement")
            return cpu.reg_read(UC_ARM_REG_R0)

        for offset in (0x5654, 0x137B8, 0x13B28, 0x828A, 0x79DC, 0xADDE, 0xAFFE):
            cpu.hook_add(u.UC_HOOK_CODE, self.intercept, begin=BIAS+offset, end=BIAS+offset)
        write(0x20000140, "4B", self.mode, 0, 0, 0)
        post(0x36)
        v = self.inputs
        if self.mode == 7:
            write(NET+12, "B", v["unit"])
            post(0x19)
            write(NET+4, "4H", *v["cm"])
            write(NET, "B", 2)
            post(0x1A)
        elif self.mode == 9:
            write(0x20000079, "B", 1)
            write(NET, "H", 0)
            post(0x1D)
            write(NET, "BBH", 3, 3, v["reg11"])
            if "peer" in v:
                # Enter the real net-task call site, intercept only hardware MDIO.
                reads = []
                def mdio(uc, ip, size, user):
                    register = uc.reg_read(UC_ARM_REG_R0)
                    reads.append(register)
                    registers = {5:v["peer"][0], 10:v["peer"][1]}
                    if "phyid" in v:
                        registers.update({2:v["phyid"]>>16,3:v["phyid"]&65535})
                    value = registers[register]
                    uc.reg_write(UC_ARM_REG_R0, value)
                    uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
                cpu.hook_add(u.UC_HOOK_CODE, mdio, begin=BIAS+0xEC58, end=BIAS+0xEC58)
                sp = 0x20010858 - 24
                cpu.reg_write(UC_ARM_REG_SP, sp)
                run(0x4C56,0x4C5A)
                require(cpu.reg_read(UC_ARM_REG_SP) == sp, "Bad net-task stack")
                self.results.update(mdio_reads=reads, status=cpu.reg_read(UC_ARM_REG_R0))
            else:
                call(0x11ECC)
            post(0x37)
        elif self.mode == 10:
            post(0x13)
            cpu.mem_map(0x40010000, 4096)
            write(GPIO_A+8, "I", v["gpio"])
            call(0x111E8)
            mv = struct.unpack("<H", cpu.mem_read(0x200000C4, 2))[0]
            adc = v["adc"]
            require(mv == (max(adc)-min(adc))*132000//4096, "Unexpected PoE voltage")
            cls = call(0x1124C)
            span = call(0xBF60)
            self.results.update(mV=mv, class_code=cls, span=span)
            write(POE, "B", v["standard"])
            write(POE+2, "BB", v["protocol"], span)
            write(POE+5, "B", cls)
            post(0x14)
            require(self.results.get("displayed_class") == cls, "Class lost before drawing")


CASES = {
    "poe": (10, dict(adc=(1600, 100, 100, 100), gpio=0x40, standard=2, protocol=2)),
    "poe_pa5": (10, dict(adc=(1600, 100, 100, 100), gpio=0x60, standard=2, protocol=2)),
    "reverse": (10, dict(adc=(200,1700,200,200), gpio=0xc0, standard=2, protocol=1)),
    "alt": (10, dict(adc=(80,80,1700,80), gpio=0x80, standard=2, protocol=3)),
    "alt_reverse": (10, dict(adc=(80,80,80,1700), gpio=0x80, standard=2, protocol=3)),
    "pairs": (10, dict(adc=(1750,100,1750,100), gpio=0, standard=2, protocol=3)),
    "length": (7, dict(cm=(1200,1300,1400,1500), unit=2)),
    "short": (7, dict(cm=(201,249,250,251), unit=2)),
    "zero": (7, dict(cm=(0,325,444,555), unit=2)),
    "out": (7, dict(cm=(0,0,0,0), unit=2)),
    "speed": (9, dict(reg11=0xA000)),
    "half": (9, dict(reg11=0x4000)),
    "fast": (9, dict(reg11=0x6000)),
    "ten": (9, dict(reg11=0)),
}

POE_EXPECT = {"poe": (4,1), "poe_pa5": (4,1), "alt": (6,3), "alt_reverse": (6,4),
              "pairs": (8,5), "reverse": (3,2)}
