"""
Microcode Control Unit and T-State Sequencer.
Generates synchronous bus control signals for instruction execution.
"""

from typing import Dict, Tuple

# Control Word Signal Bitmasks
HLT     = 1 << 0   # Halt Clock
MI      = 1 << 1   # Memory Address Register In
RI      = 1 << 2   # RAM In (Write)
RO      = 1 << 3   # RAM Out (Read)
IO      = 1 << 4   # Instruction Register Out
II      = 1 << 5   # Instruction Register In
AI      = 1 << 6   # A-Register In
AO      = 1 << 7   # A-Register Out
EO      = 1 << 8   # ALU Result Out
SU      = 1 << 9   # ALU Subtract Mode
BI      = 1 << 10  # B-Register In
OI      = 1 << 11  # Output Register In
CE      = 1 << 12  # Counter Enable (PC++)
CO      = 1 << 13  # Counter Out (PC onto Bus)
J       = 1 << 14  # Jump (Bus into PC)
FI      = 1 << 15  # Flags Register In
ALU_AND = 1 << 16  # ALU Bitwise AND Mode
ALU_OR  = 1 << 17  # ALU Bitwise OR Mode

# 4-bit Opcodes
OP_NOP = 0x0
OP_LDA = 0x1
OP_ADD = 0x2
OP_SUB = 0x3
OP_STA = 0x4
OP_LDI = 0x5
OP_JMP = 0x6
OP_JZ  = 0x7
OP_JC  = 0x8
OP_JNZ = 0x9
OP_JNC = 0xA
OP_CMP = 0xB
OP_AND = 0xC
OP_OR  = 0xD
OP_OUT = 0xE
OP_HLT = 0xF


class ControlUnit:
    """
    Microcode instruction decoder and 6-step timing ring counter (T0-T5).
    """

    def __init__(self):
        self.t_state = 0

    def reset(self) -> None:
        self.t_state = 0

    def step_t_state(self) -> int:
        curr = self.t_state
        self.t_state = (self.t_state + 1) % 6
        return curr

    def get_control_word(self, opcode: int, flag_z: int, flag_c: int) -> int:
        """
        Returns active control signals bitmask for current (t_state, opcode, flags).
        """
        t = self.t_state

        # T0 & T1: Universal Fetch Cycle
        if t == 0:
            return CO | MI
        elif t == 1:
            return RO | II | CE
        elif t == 2:
            return 0  # Internal instruction decode

        # T3..T5: Execute Cycle per Opcode
        op = opcode & 0x0F

        if op == OP_NOP:
            return 0

        elif op == OP_LDA:
            if t == 3: return IO | MI
            if t == 4: return RO | AI

        elif op == OP_ADD:
            if t == 3: return IO | MI
            if t == 4: return RO | BI
            if t == 5: return EO | AI | FI

        elif op == OP_SUB:
            if t == 3: return IO | MI
            if t == 4: return RO | BI
            if t == 5: return EO | AI | SU | FI

        elif op == OP_STA:
            if t == 3: return IO | MI
            if t == 4: return AO | RI

        elif op == OP_LDI:
            if t == 3: return IO | AI

        elif op == OP_JMP:
            if t == 3: return IO | J

        elif op == OP_JZ:
            if t == 3 and flag_z: return IO | J

        elif op == OP_JC:
            if t == 3 and flag_c: return IO | J

        elif op == OP_JNZ:
            if t == 3 and not flag_z: return IO | J

        elif op == OP_JNC:
            if t == 3 and not flag_c: return IO | J

        elif op == OP_CMP:
            if t == 3: return IO | MI
            if t == 4: return RO | BI
            if t == 5: return SU | FI  # Subtract without writing AI, update flags

        elif op == OP_AND:
            if t == 3: return IO | MI
            if t == 4: return RO | BI
            if t == 5: return EO | AI | FI | ALU_AND

        elif op == OP_OR:
            if t == 3: return IO | MI
            if t == 4: return RO | BI
            if t == 5: return EO | AI | FI | ALU_OR

        elif op == OP_OUT:
            if t == 3: return AO | OI

        elif op == OP_HLT:
            if t == 3: return HLT

        return 0
