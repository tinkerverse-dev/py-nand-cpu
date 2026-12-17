"""CLI demo assembling and executing a Fibonacci sequence on the 8-bit NAND CPU."""

from __future__ import annotations

import argparse

from .assembler import assemble
from .cpu import Cpu8Bit
from .display import render_7segment_ascii

FIB_PROGRAM = """
LDI 1
STA num1
STA num2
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
num1: DB 0
num2: DB 0
temp: DB 0
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Execute Fibonacci demo on simulated 8-bit NAND CPU")
    parser.add_argument("--max-micro-steps", type=int, default=1200)
    args = parser.parse_args()

    program_bytes = assemble(FIB_PROGRAM)
    cpu = Cpu8Bit()
    cpu.load_program(program_bytes)
    cpu.run(max_micro_steps=args.max_micro_steps)
    print(f"Halted: {cpu.is_halted} | Final OUT: {cpu.out_reg.value}")
    print(render_7segment_ascii(cpu.out_reg.value % 10))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
