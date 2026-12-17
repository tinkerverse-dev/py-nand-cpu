"""
8-Bit Ripple-Carry Arithmetic Logic Unit (ALU).
Constructed from half adders, full adders, and status flag generators (Z, C, N, V).
"""

from typing import Tuple
from .gates import gate_xor, gate_and, gate_or, gate_not


def half_adder(a: int, b: int) -> Tuple[int, int]:
    """1-bit Half Adder: Returns (Sum, Carry)."""
    sum_bit = gate_xor(a & 1, b & 1)
    carry_bit = gate_and(a & 1, b & 1)
    return sum_bit, carry_bit


def full_adder(a: int, b: int, cin: int) -> Tuple[int, int]:
    """1-bit Full Adder with Carry-In: Returns (Sum, CarryOut)."""
    s1, c1 = half_adder(a & 1, b & 1)
    sum_bit, c2 = half_adder(s1, cin & 1)
    cout = gate_or(c1, c2)
    return sum_bit, cout


def ripple_carry_adder_8bit(a: int, b: int, cin: int = 0) -> Tuple[int, int]:
    """
    8-bit Ripple Carry Adder.
    Chains 8 full adders sequentially.
    Returns (result_8bit, carry_out).
    """
    res = 0
    carry = cin & 1
    for i in range(8):
        bit_a = (a >> i) & 1
        bit_b = (b >> i) & 1
        sum_bit, carry = full_adder(bit_a, bit_b, carry)
        res |= (sum_bit << i)
    return res, carry


class ALU8:
    """
    8-bit Arithmetic Logic Unit with flag generation.
    Supports Addition, Subtraction (Two's Complement), AND, OR, XOR, NOT, SHL, SHR.
    """

    OP_ADD = 0
    OP_AND = 1
    OP_OR  = 2
    OP_XOR = 3
    OP_NOT = 4
    OP_SHL = 5
    OP_SHR = 6

    @staticmethod
    def execute(a: int, b: int, subtract: bool = False, op: int = OP_ADD) -> Tuple[int, int, int, int, int]:
        """
        Executes operation on inputs A and B.
        Returns: (result_8bit, flag_zero, flag_carry, flag_negative, flag_overflow).
        """
        a_byte = a & 0xFF
        b_byte = b & 0xFF
        cout = 0
        overflow = 0

        if op == ALU8.OP_ADD:
            if not subtract:
                # A + B
                res, cout = ripple_carry_adder_8bit(a_byte, b_byte, cin=0)
                # Overflow occurs when two same-sign numbers sum to opposite sign
                overflow = 1 if ((~(a_byte ^ b_byte) & (a_byte ^ res)) & 0x80) else 0
            else:
                # A - B = A + (~B) + 1
                b_inv = b_byte ^ 0xFF
                res, cout = ripple_carry_adder_8bit(a_byte, b_inv, cin=1)
                # Overflow in subtraction occurs when operands have different signs
                overflow = 1 if (((a_byte ^ b_byte) & (a_byte ^ res)) & 0x80) else 0
        elif op == ALU8.OP_AND:
            res = a_byte & b_byte
        elif op == ALU8.OP_OR:
            res = a_byte | b_byte
        elif op == ALU8.OP_XOR:
            res = a_byte ^ b_byte
        elif op == ALU8.OP_NOT:
            res = (~a_byte) & 0xFF
        elif op == ALU8.OP_SHL:
            res = (a_byte << 1) & 0xFF
            cout = (a_byte >> 7) & 1
        elif op == ALU8.OP_SHR:
            res = (a_byte >> 1) & 0xFF
            cout = a_byte & 1
        else:
            raise ValueError(f"Unknown ALU operation code: {op}")

        res = res & 0xFF
        flag_z = 1 if res == 0 else 0
        flag_c = cout
        flag_n = (res >> 7) & 1
        flag_v = overflow

        return res, flag_z, flag_c, flag_n, flag_v

