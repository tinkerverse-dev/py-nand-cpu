# py-nand-cpu

An 8-bit stored-program computer constructed bottom-up from primitive two-input NAND logic gates in pure Python 3.11.

Every combinational and sequential component builds directly on `gate_nand`: `NOT`, `AND`, `OR`, `XOR`, multiplexers, half/full adders, an 8-bit ripple-carry ALU with `Z`/`C`/`N`/`V` flags, D flip-flops, 8-bit registers, 256-byte SRAM, a 6-T-state microcode control unit with EEPROM matrix generation, a 74LS47 7-segment display decoder, and a two-pass assembler/disassembler.

## Architecture

```text
src/nand_cpu/
|-- gates.py         # Primitive NAND gate -> NOT/AND/OR/XOR/MUX/tristate bus
|-- alu.py           # Ripple-carry 8-bit ALU and condition flag logic
|-- memory.py        # DFlipFlop, Register8, ProgramCounter, and 256B SRAM
|-- control_unit.py  # 6-stage T0-T5 microcode ROM and bus-contention guard
|-- cpu.py           # Bus-coupled Cpu8Bit clock cycle executor
|-- assembler.py     # Two-pass assembler, hex/dec/char literals, and disassembler
|-- display.py       # 74LS47 BCD-to-7-segment ASCII renderer
`-- cli.py           # Fibonacci execution demo
```

## Quick Start

```bash
python -m unittest discover -s tests -v
PYTHONPATH=src python -m nand_cpu.cli
```

## Scope Boundaries

Signal propagation runs discrete integer states (`0` and `1`) per clock step without analog timing delays or physical gate capacitance.

## License

MIT License. See [LICENSE](LICENSE).
