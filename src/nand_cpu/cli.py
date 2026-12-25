"""CLI demo assembling and executing a Fibonacci sequence on the 8-bit NAND CPU."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from .assembler import assemble
from .cpu import Cpu8Bit
from .display import render_7segment_ascii

# 14-byte program: all code and data addresses fit strictly inside the 4-bit (0..15) operand range.
FIB_PROGRAM = """
loop:
LDA num1
ADD num2
JC end
OUT
STA temp
LDA num2
STA num1
LDA temp
STA num2
JMP loop
end:
HLT
num1: DB 1
num2: DB 1
temp: DB 0
"""


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Execute Fibonacci demo on simulated 8-bit NAND CPU")
    parser.add_argument("--max-micro-steps", type=int, default=1200)
    args = parser.parse_args(argv)

    if args.max_micro_steps <= 0:
        print("Error: --max-micro-steps must be positive", file=sys.stderr)
        return 1

    program_bytes = assemble(FIB_PROGRAM, strict_bounds=True)
    cpu = Cpu8Bit()
    cpu.load_program(program_bytes)
    steps = cpu.run(max_micro_steps=args.max_micro_steps)
    print(f"Halted: {cpu.is_halted} | Micro-steps: {steps} | Final OUT: {cpu.out_reg.value} (0x{cpu.out_reg.value:02X})")
    print(render_7segment_ascii(cpu.out_reg.value))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
