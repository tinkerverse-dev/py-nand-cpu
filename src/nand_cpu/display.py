"""
74LS47 7-Segment Active-Low Decoder and Visual Display Simulation.
Translates 8-bit output register data into 7-segment LED cathode states [a, b, c, d, e, f, g].
"""

from typing import Dict, List, Tuple

# Segment bitmasks: [a, b, c, d, e, f, g] -> 1 = LED on, 0 = LED off
SEGMENT_MAP: Dict[int, List[int]] = {
    0x0: [1, 1, 1, 1, 1, 1, 0],  # 0
    0x1: [0, 1, 1, 0, 0, 0, 0],  # 1
    0x2: [1, 1, 0, 1, 1, 0, 1],  # 2
    0x3: [1, 1, 1, 1, 0, 0, 1],  # 3
    0x4: [0, 1, 1, 0, 0, 1, 1],  # 4
    0x5: [1, 0, 1, 1, 0, 1, 1],  # 5
    0x6: [1, 0, 1, 1, 1, 1, 1],  # 6
    0x7: [1, 1, 1, 0, 0, 0, 0],  # 7
    0x8: [1, 1, 1, 1, 1, 1, 1],  # 8
    0x9: [1, 1, 1, 1, 0, 1, 1],  # 9
    0xA: [1, 1, 1, 0, 1, 1, 1],  # A
    0xB: [0, 0, 1, 1, 1, 1, 1],  # b
    0xC: [1, 0, 0, 1, 1, 1, 0],  # C
    0xD: [0, 1, 1, 1, 1, 0, 1],  # d
    0xE: [1, 0, 0, 1, 1, 1, 1],  # E
    0xF: [1, 0, 0, 0, 1, 1, 1],  # F
}


def decode_7segment(digit: int) -> List[int]:
    """
    Decodes 4-bit nibble into 7-segment cathode signals [a, b, c, d, e, f, g].
    """
    val = digit & 0x0F
    return list(SEGMENT_MAP.get(val, [0, 0, 0, 0, 0, 0, 0]))


def render_7segment_ascii(value: int) -> str:
    """
    Renders 2-digit hex byte as ASCII 7-segment display representation.
    """
    hi = (value >> 4) & 0x0F
    lo = value & 0x0F
    seg_hi = decode_7segment(hi)
    seg_lo = decode_7segment(lo)

    # Line 1: '._.' top
    l1_hi = " _ " if seg_hi[0] else "   "
    l1_lo = " _ " if seg_lo[0] else "   "

    # Line 2: '|._.|' f, g, b
    l2_hi = ("|" if seg_hi[5] else " ") + ("_" if seg_hi[6] else " ") + ("|" if seg_hi[1] else " ")
    l2_lo = ("|" if seg_lo[5] else " ") + ("_" if seg_lo[6] else " ") + ("|" if seg_lo[1] else " ")

    # Line 3: '|._.|' e, d, c
    l3_hi = ("|" if seg_hi[4] else " ") + ("_" if seg_hi[3] else " ") + ("|" if seg_hi[2] else " ")
    l3_lo = ("|" if seg_lo[4] else " ") + ("_" if seg_lo[3] else " ") + ("|" if seg_lo[2] else " ")

    return f"{l1_hi}  {l1_lo}\n{l2_hi}  {l2_lo}\n{l3_hi}  {l3_lo}"

