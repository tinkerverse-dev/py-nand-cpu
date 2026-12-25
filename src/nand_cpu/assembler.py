"""
Two-Pass 8-Bit Assembly Compiler and Disassembler.
Converts symbolic assembly instructions and labels to/from binary bytecode.
"""

from __future__ import annotations

from typing import Dict, List, Tuple
from .control_unit import (
    OP_NOP, OP_LDA, OP_ADD, OP_SUB, OP_STA, OP_LDI,
    OP_JMP, OP_JZ, OP_JC, OP_JNZ, OP_JNC, OP_CMP,
    OP_AND, OP_OR, OP_OUT, OP_HLT,
)

OPCODE_MAP: Dict[str, int] = {
    "NOP": OP_NOP,
    "LDA": OP_LDA,
    "ADD": OP_ADD,
    "SUB": OP_SUB,
    "STA": OP_STA,
    "LDI": OP_LDI,
    "JMP": OP_JMP,
    "JZ":  OP_JZ,
    "JC":  OP_JC,
    "JNZ": OP_JNZ,
    "JNC": OP_JNC,
    "CMP": OP_CMP,
    "AND": OP_AND,
    "OR":  OP_OR,
    "OUT": OP_OUT,
    "HLT": OP_HLT,
}

REVERSE_OPCODE_MAP: Dict[int, str] = {v: k for k, v in OPCODE_MAP.items()}
ZERO_OPERAND_OPS = {"NOP", "OUT", "HLT"}


def parse_int_literal(val_str: str) -> int:
    """
    Parses numeric literals across bases:
    - Hex: '$1F' or '0x1F'
    - Binary: '%1010' or '0b1010'
    - Decimal: '42'
    """
    s = val_str.strip()
    if not s:
        raise ValueError("Empty integer literal")
    if s.startswith("$"):
        return int(s[1:], 16)
    elif s.startswith("%"):
        return int(s[1:], 2)
    return int(s, 0)


def assemble(source: str, strict_bounds: bool = False) -> bytes:
    """
    Compiles assembly source text to machine bytecode.
    Supports comments starting with ';', label definitions, and DB/DATA directives.
    When strict_bounds=True, rejects 4-bit instruction operands outside [0, 15]
    and DB/DATA values outside [0, 255].
    """
    lines = source.splitlines()
    labels: Dict[str, int] = {}
    cleaned_tokens: List[Tuple[int, List[str]]] = []
    current_addr = 0

    # Pass 1: Label Resolution
    for line in lines:
        code = line.split(";", 1)[0].strip()
        if not code:
            continue

        if ":" in code:
            lbl_part, rest = code.split(":", 1)
            label_name = lbl_part.strip()
            if not label_name or not label_name.replace("_", "").isalnum():
                raise ValueError(f"Invalid label name: {label_name!r}")
            if label_name in labels:
                raise ValueError(f"Duplicate label definition: {label_name!r}")
            labels[label_name] = current_addr
            code = rest.strip()
            if not code:
                continue

        tokens = code.replace(",", " ").split()
        if not tokens:
            continue

        cleaned_tokens.append((current_addr, tokens))
        current_addr += 1

    # Pass 2: Bytecode Generation
    bytecode = bytearray()
    for _addr, tokens in cleaned_tokens:
        mnemonic = tokens[0].upper()

        if mnemonic in ("DB", "DATA"):
            if len(tokens) < 2:
                raise ValueError(f"{mnemonic} directive requires an operand")
            val_str = tokens[1]
            val = labels[val_str] if val_str in labels else parse_int_literal(val_str)
            if strict_bounds and not (0 <= val <= 0xFF):
                raise ValueError(f"{mnemonic} operand out of 8-bit range [0, 255]: {val}")
            bytecode.append(val & 0xFF)

        elif mnemonic in OPCODE_MAP:
            op = OPCODE_MAP[mnemonic]
            operand = 0
            if len(tokens) > 1:
                arg = tokens[1]
                operand = labels[arg] if arg in labels else parse_int_literal(arg)
                if strict_bounds and not (0 <= operand <= 0x0F):
                    raise ValueError(
                        f"{mnemonic} operand {arg!r} ({operand}) exceeds 4-bit address/immediate range [0, 15]"
                    )
            elif mnemonic not in ZERO_OPERAND_OPS:
                raise ValueError(f"Instruction {mnemonic} requires an operand")

            instruction_byte = ((op & 0x0F) << 4) | (operand & 0x0F)
            bytecode.append(instruction_byte)
        else:
            raise ValueError(f"Unknown assembly instruction: {mnemonic}")

    return bytes(bytecode)


def disassemble(binary: bytes) -> str:
    """
    Decompiles machine bytecode bytes into canonical assembly text.
    """
    lines = []
    for b in binary:
        op = (b >> 4) & 0x0F
        operand = b & 0x0F
        if op in REVERSE_OPCODE_MAP:
            mnemonic = REVERSE_OPCODE_MAP[op]
            if mnemonic in ZERO_OPERAND_OPS:
                lines.append(mnemonic)
            else:
                lines.append(f"{mnemonic} {operand}")
        else:
            lines.append(f"DB {b}")
    return "\n".join(lines)
