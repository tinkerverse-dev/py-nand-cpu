"""
Sequential Logic Elements: D-FlipFlop, Registers, Program Counter, and SRAM.
"""

from __future__ import annotations

from typing import Optional
from .gates import TristateBuffer


class DFlipFlop:
    """
    Positive edge-triggered D Flip-Flop.
    Updates stored state Q on transition from clk=0 to clk=1.
    """

    def __init__(self, initial_state: int = 0):
        self.q = initial_state & 1
        self.prev_clk = 0

    def tick(self, d: int, clk: int) -> int:
        if self.prev_clk == 0 and clk == 1:
            self.q = d & 1
        self.prev_clk = clk & 1
        return self.q


class Register8:
    """
    8-bit Data Register with load enable and tristate output buffer.
    """

    def __init__(self, initial_value: int = 0):
        self.value = initial_value & 0xFF

    def tick(self, bus_val: Optional[int], load: int) -> None:
        """Loads data from common bus if load signal is active."""
        if load and bus_val is not None:
            self.value = bus_val & 0xFF

    def read(self, enable_out: int) -> Optional[int]:
        """Places register content on common bus if enable_out is active."""
        return TristateBuffer.transfer(self.value, enable_out)

    def reset(self) -> None:
        self.value = 0


class ProgramCounter:
    """
    8-bit Program Counter (PC) with count increment and jump load.
    """

    def __init__(self):
        self.value = 0

    def tick(self, bus_val: Optional[int], count_enable: int, jump_load: int) -> None:
        if jump_load and bus_val is not None:
            self.value = bus_val & 0xFF
        elif count_enable:
            self.value = (self.value + 1) & 0xFF

    def read(self, enable_out: int) -> Optional[int]:
        return TristateBuffer.transfer(self.value, enable_out)

    def reset(self) -> None:
        self.value = 0


class Sram256:
    """
    256-Byte Static Random Access Memory (SRAM) with Memory Address Register (MAR).
    """

    def __init__(self):
        self.memory = bytearray(256)
        self.mar = 0

    def load_mar(self, addr: int) -> None:
        """Latch memory address into MAR."""
        self.mar = addr & 0xFF

    def tick(self, bus_val: Optional[int], write_enable: int) -> None:
        """Write bus value into memory[MAR] if write_enable is active."""
        if write_enable and bus_val is not None:
            self.memory[self.mar] = bus_val & 0xFF

    def read(self, read_enable: int) -> Optional[int]:
        """Read memory[MAR] onto bus if read_enable is active."""
        return TristateBuffer.transfer(self.memory[self.mar], read_enable)

    def load_binary(self, binary: bytes, offset: int = 0) -> None:
        """Pre-populate memory buffer with program code or data."""
        if offset < 0 or offset > 256:
            raise ValueError(f"SRAM load offset out of range [0, 256]: {offset}")
        if offset + len(binary) > 256:
            raise ValueError(
                f"Program of {len(binary)} bytes at offset {offset} exceeds 256-byte SRAM"
            )
        self.memory[offset : offset + len(binary)] = binary
