"""
Discrete Logic Gates and Tristate Bus Buffers.
Constructed from universal NAND gate logic.
"""

from typing import Optional


def gate_nand(a: int, b: int) -> int:
    """Universal NAND gate."""
    return 0 if (bool(a) and bool(b)) else 1


def gate_not(a: int) -> int:
    """Inverter (NOT) constructed from NAND."""
    return gate_nand(a, a)


def gate_and(a: int, b: int) -> int:
    """AND gate: NOT(NAND(a, b))."""
    return gate_not(gate_nand(a, b))


def gate_or(a: int, b: int) -> int:
    """OR gate: NAND(NOT(a), NOT(b)) via De Morgan's Law."""
    return gate_nand(gate_not(a), gate_not(b))


def gate_nor(a: int, b: int) -> int:
    """NOR gate: NOT(OR(a, b))."""
    return gate_not(gate_or(a, b))


def gate_xor(a: int, b: int) -> int:
    """XOR gate: (A OR B) AND NAND(A, B)."""
    return gate_and(gate_or(a, b), gate_nand(a, b))


def gate_xnor(a: int, b: int) -> int:
    """XNOR gate: NOT(XOR(a, b))."""
    return gate_not(gate_xor(a, b))


def multiplexer_2to1(d0: int, d1: int, select: int) -> int:
    """2-to-1 Multiplexer."""
    sel = 1 if select else 0
    return gate_or(gate_and(d0, gate_not(sel)), gate_and(d1, sel))


class TristateBuffer:
    """
    Tristate Buffer for bus contention isolation.
    When enabled=1, passes 8-bit input value.
    When enabled=0, output is High-Impedance (None).
    """

    @staticmethod
    def transfer(data: int, enable: int) -> Optional[int]:
        if enable:
            return data & 0xFF
        return None

