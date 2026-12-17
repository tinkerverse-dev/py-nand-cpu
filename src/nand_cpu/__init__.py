"""
Discrete Logic Gates to 8-Bit Microprocessor Package.
From NAND primitives to ALU, Registers, SRAM, Microcode Sequencer, Assembler, and 7-Segment Display.
"""

from .gates import (
    gate_nand,
    gate_not,
    gate_and,
    gate_or,
    gate_nor,
    gate_xor,
    gate_xnor,
    multiplexer_2to1,
    TristateBuffer,
)
from .alu import (
    half_adder,
    full_adder,
    ripple_carry_adder_8bit,
    ALU8,
)
from .memory import (
    DFlipFlop,
    Register8,
    ProgramCounter,
    Sram256,
)
from .control_unit import (
    ControlUnit,
    HLT, MI, RI, RO, IO, II, AI, AO,
    EO, SU, BI, OI, CE, CO, J, FI,
    ALU_AND, ALU_OR,
    OP_NOP, OP_LDA, OP_ADD, OP_SUB, OP_STA, OP_LDI,
    OP_JMP, OP_JZ, OP_JC, OP_JNZ, OP_JNC, OP_CMP,
    OP_AND, OP_OR, OP_OUT, OP_HLT,
)
from .assembler import (
    assemble,
    disassemble,
    parse_int_literal,
)
from .cpu import Cpu8Bit
from .display import decode_7segment, render_7segment_ascii

__all__ = [
    "ALU8",
    "ALU_AND",
    "ALU_OR",
    "ControlUnit",
    "Cpu8Bit",
    "DFlipFlop",
    "ProgramCounter",
    "Register8",
    "Sram256",
    "TristateBuffer",
    "assemble",
    "decode_7segment",
    "disassemble",
    "full_adder",
    "gate_and",
    "gate_nand",
    "gate_nor",
    "gate_not",
    "gate_or",
    "gate_xnor",
    "gate_xor",
    "half_adder",
    "multiplexer_2to1",
    "parse_int_literal",
    "render_7segment_ascii",
    "ripple_carry_adder_8bit",
]
