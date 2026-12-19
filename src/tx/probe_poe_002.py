"""Reproduce the acquisition decision of TX 002 with synthetic ADC/GPIO inputs."""
import json
import struct
from pathlib import Path
from aap002 import DEST, NAME, OUT, digest, require
from render010 import BIAS, render, u, Image
from emulate_measurements_209 import Scene, POE, GPIO_A
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC


class Sequence(Scene):
    def __init__(self, events):
        super().__init__(10)
        self.events = events
        self.rows = []
        self.samples = []
        self.pending = []

    def __call__(self, cpu, run, dispatch):
        def watch(uc, ip, size, user):
            off = ip-BIAS
            if off == 0x1124C:
                self.samples.append(len(self.rows))
            elif off in (0xB07C,0x13B8C):
                if off == 0xB07C:
                    self.pending.append(uc.reg_read(UC_ARM_REG_R0))
                uc.reg_write(UC_ARM_REG_R0,1)
                uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
            else:
                self.intercept(uc,ip,size,user)

        def send(mid):
            ptr = 0x20002ff0
            cpu.mem_write(ptr,bytes([mid]))
            cpu.reg_write(UC_ARM_REG_R0,ptr)
            cpu.reg_write(UC_ARM_REG_LR,(BIAS+0x1198)|1)
            cpu.reg_write(UC_ARM_REG_SP,0x20010840)
            run(0xb168,0x1198)
            require(cpu.reg_read(UC_ARM_REG_SP)==0x20010840,'Unbalanced stack')

        def drain():
            while self.queue:
                mid,p = self.queue.popleft()
                dispatch(mid,p)

        for off in (0x1124C,0xB07C,0x13B8C,0x5654,0x137B8,0x13B28,0x828A,0x79DC,0xAFFE):
            cpu.hook_add(u.UC_HOOK_CODE,watch,begin=BIAS+off,end=BIAS+off)
        cpu.mem_map(0x40010000,4096)
        cpu.mem_write(0x20000140, bytes([10,0,0,0]))
        dispatch(0x36)
        dispatch(0x13)
        drain()
        for adc, pins in self.events:
            self.inputs["adc"] = [100+adc,100,100,100] if isinstance(adc,int) else list(adc)
            cpu.mem_write(GPIO_A+8,struct.pack("<I",pins))
            send(1)
            while self.pending:
                mid = self.pending.pop(0)
                require(mid==2,'Unexpected queued event')
                send(mid)
            drain()
            std,_,proto,span,_,cls=cpu.mem_read(POE,6)
            mv=struct.unpack('<H',cpu.mem_read(0x200000c4,2))[0]
            self.rows.append([mv,pins,std,proto,span,cls])
