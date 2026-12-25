"""
8-Bit Microprocessor Core Integration.
Coordinates Shared Data Bus, ALU, Microcode Control Unit, Registers, and Memory.
"""

from __future__ import annotations

from typing import List, Optional
from .alu import ALU8
from .memory import Register8, ProgramCounter, Sram256
from .control_unit import (
    ControlUnit, HLT, MI, RI, RO, IO, II, AI, AO,
    EO, SU, BI, OI, CE, CO, J, FI, ALU_AND, ALU_OR,
)


class Cpu8Bit:
    """
    Clock-stepped 8-bit digital microprocessor with common data bus.
    """

    def __init__(self):
        self.pc = ProgramCounter()
        self.sram = Sram256()
        self.reg_a = Register8()
        self.reg_b = Register8()
        self.ir = Register8()
        self.out_reg = Register8()
        self.control_unit = ControlUnit()

        self.flag_z = 0
        self.flag_c = 0
        self.is_halted = False
        self.bus: Optional[int] = None
        self.trace_log: List[str] = []

    def reset(self) -> None:
        self.pc.reset()
        self.reg_a.reset()
        self.reg_b.reset()
        self.ir.reset()
        self.out_reg.reset()
        self.control_unit.reset()
        self.flag_z = 0
        self.flag_c = 0
        self.is_halted = False
        self.bus = None
        self.trace_log.clear()

    def load_program(self, binary: bytes, offset: int = 0) -> None:
        """Loads machine code into SRAM."""
        self.sram.load_binary(binary, offset)

    def step(self) -> bool:
        """
        Executes a single T-state clock cycle.
        Returns False if halted, True otherwise.
        """
        if self.is_halted:
            return False

        t = self.control_unit.t_state
        opcode = (self.ir.value >> 4) & 0x0F
        cw = self.control_unit.get_control_word(opcode, self.flag_z, self.flag_c)

        if cw & HLT:
            self.is_halted = True
            return False

        # 1. Hardware Bus Contention Protection
        out_signals = [bool(cw & CO), bool(cw & RO), bool(cw & AO), bool(cw & IO), bool(cw & EO)]
        if sum(out_signals) > 1:
            raise RuntimeError("Hardware Bus Contention Detected: multiple modules driving common data bus simultaneously")

        # 2. Bus Arbitration (Out signals)
        self.bus = None
        alu_res, alu_z, alu_c = 0, 0, 0

        if cw & CO:
            self.bus = self.pc.read(1)
        elif cw & RO:
            self.bus = self.sram.read(1)
        elif cw & AO:
            self.bus = self.reg_a.read(1)
        elif cw & IO:
            # Lower 4 bits of Instruction Register represent memory address or operand
            self.bus = self.ir.value & 0x0F
        elif cw & EO:
            is_sub = bool(cw & SU)
            op = ALU8.OP_AND if (cw & ALU_AND) else (ALU8.OP_OR if (cw & ALU_OR) else ALU8.OP_ADD)
            alu_res, alu_z, alu_c, _, _ = ALU8.execute(self.reg_a.value, self.reg_b.value, subtract=is_sub, op=op)
            self.bus = alu_res
        elif (cw & SU) and (cw & FI):
            # CMP instruction: evaluate subtraction flags without placing output on bus
            _, alu_z, alu_c, _, _ = ALU8.execute(self.reg_a.value, self.reg_b.value, subtract=True, op=ALU8.OP_ADD)

        # 3. Clock Tick (In signals)
        if (cw & MI) and self.bus is not None:
            self.sram.load_mar(self.bus)

        if (cw & RI) and self.bus is not None:
            self.sram.tick(self.bus, 1)

        if (cw & II) and self.bus is not None:
            self.ir.tick(self.bus, 1)

        if (cw & AI) and self.bus is not None:
            self.reg_a.tick(self.bus, 1)

        if (cw & BI) and self.bus is not None:
            self.reg_b.tick(self.bus, 1)

        if (cw & OI) and self.bus is not None:
            self.out_reg.tick(self.bus, 1)

        if (cw & J) and self.bus is not None:
            self.pc.tick(self.bus, count_enable=0, jump_load=1)
        elif cw & CE:
            self.pc.tick(None, count_enable=1, jump_load=0)

        if cw & FI:
            self.flag_z = alu_z
            self.flag_c = alu_c

        # Record debug trace
        self.trace_log.append(
            f"T{t} | PC:{self.pc.value:02X} IR:{self.ir.value:02X} A:{self.reg_a.value:02X} "
            f"B:{self.reg_b.value:02X} OUT:{self.out_reg.value:02X} BUS:{self.bus if self.bus is not None else 'Z'}"
        )

        # Advance timing ring counter
        self.control_unit.step_t_state()
        return True

    def step_instruction(self) -> bool:
        """
        Executes micro-steps until instruction completes (returns to T0) or halts.
        """
        if self.is_halted:
            return False

        while not self.is_halted:
            self.step()
            if self.control_unit.t_state == 0 or self.is_halted:
                break
        return not self.is_halted

    def run(self, max_micro_steps: int = 5000) -> int:
        """
        Executes CPU until HLT or step limit reached.
        Returns number of micro-steps executed.
        """
        if max_micro_steps < 0:
            raise ValueError("max_micro_steps must be non-negative")
        steps = 0
        while steps < max_micro_steps and not self.is_halted:
            if not self.step():
                break
            steps += 1
        return steps

    def export_microcode_rom(self) -> bytes:
        """
        Generates 2D binary ROM table for hardware EEPROM programming.
        Address layout: (flags[2 bits] << 7) | (opcode[4 bits] << 3) | (t_state[3 bits]).
        Each entry is a 24-bit control word (3 bytes).
        """
        rom = bytearray(512 * 3)  # 512 entries x 3 bytes
        cu = ControlUnit()

        for flags in range(4):  # Z = bit 0, C = bit 1
            z = flags & 1
            c = (flags >> 1) & 1
            for op in range(16):
                for t in range(6):
                    cu.t_state = t
                    cw = cu.get_control_word(op, z, c)
                    addr = (flags << 7) | (op << 3) | t
                    offset = addr * 3
                    rom[offset] = cw & 0xFF
                    rom[offset + 1] = (cw >> 8) & 0xFF
                    rom[offset + 2] = (cw >> 16) & 0xFF

        return bytes(rom)
