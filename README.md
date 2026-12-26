# py-nand-cpu

[![CI](https://github.com/tinkerverse-dev/py-nand-cpu/actions/workflows/ci.yml/badge.svg)](https://github.com/tinkerverse-dev/py-nand-cpu/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An 8-bit stored-program microprocessor constructed bottom-up from primitive two-input NAND logic gates in pure Python using only the standard library.

Every combinational and sequential block derives from `gate_nand`: `NOT`, `AND`, `OR`, `XOR`, multiplexers, half/full adders, an 8-bit ripple-carry ALU with `Z`/`C`/`N`/`V` flags, positive edge-triggered D flip-flops, 8-bit registers, 256-byte SRAM, a 6-T-state microcode control unit with 1,536-byte EEPROM matrix export, a 74LS47 7-segment decoder, and a two-pass assembler/disassembler.

## Architecture

```text
+-------------------------------------------------------------------------+
|                           8-Bit Common Data Bus                         |
+----+---------+----------+-----------+----------+-----------+------------+
     |         |          |           |          |           |
  +--+--+   +--+---+   +--+---+   +---+---+   +--+--+   +----+-----+
  | PC  |   | MAR  |   | SRAM |   |  IR   |   | Reg |   |  OUT +   |
  | 8-b |   | 8-b  |   | 256B |   | op|im |   | A/B |   |  74LS47  |
  +-----+   +------+   +------+   +---+---+   +--+--+   +----------+
                                      |          |
                                 +----+----+  +--+---+
                                 | Control |  | ALU8 | (ripple-carry + Z/C/N/V)
                                 | T0..T5  |  +------+
                                 +---------+
                     (All gates synthesized from gate_nand)
```

```text
src/nand_cpu/
|-- gates.py         # Primitive NAND -> NOT/AND/OR/NOR/XOR/XNOR/MUX/TristateBuffer
|-- alu.py           # Half/full adders, 8-bit ripple-carry adder, ALU8 with flags
|-- memory.py        # DFlipFlop, Register8, ProgramCounter, bounds-checked Sram256
|-- control_unit.py  # 6-stage T0-T5 microcode decoder and 18 control signals
|-- cpu.py           # Bus-coupled Cpu8Bit, contention guard, and EEPROM ROM export
|-- assembler.py     # Two-pass assembler (optional strict 4-bit bounds) & disassembler
|-- display.py       # 74LS47 hex-to-7-segment decoder and ASCII display renderer
`-- cli.py           # 14-byte Fibonacci execution demo fitting strictly in 4-bit RAM
```

## Quick Start

Run the full gate, ALU, microcode, assembler, and CLI test suite:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Run the Fibonacci CLI demo:

```bash
PYTHONPATH=src python -m nand_cpu.cli
```

Sample output:

```text
Halted: True | Micro-steps: 681 | Final OUT: 233 (0xE9)
 _    _ 
|_   |_|
|_    _|
```

## Design Trade-Offs and Scope

- **4-bit operand field (SAP-1 / Ben Eater ISA)**: Each instruction packs a 4-bit opcode and 4-bit operand/address into a single byte (`0x0..0xF`). Pass `strict_bounds=True` to `assemble()` to enforce 4-bit address bounds and catch accidental wrap-around (while preserving default modulo masking for legacy examples).
- **Hardware bus-contention guard**: `Cpu8Bit.step()` checks active output enables (`CO`, `RO`, `AO`, `IO`, `EO`) on every T-state and raises `RuntimeError` if two units drive the shared bus simultaneously.
- **Discrete clock-stepped logic**: Signals evaluate as crisp `0`/`1` integers per T-state rather than continuous SPICE voltage or propagation-delay curves.

## License

MIT License. See [LICENSE](LICENSE).
