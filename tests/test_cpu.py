"""
Comprehensive Unit Test Suite for Discrete Logic Gates to 8-Bit CPU.
Covers Gate Logic, ALU, Registers, SRAM, Microcode Control, Assembler, and Execution.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from nand_cpu.gates import (
    gate_nand, gate_not, gate_and, gate_or, gate_nor,
    gate_xor, gate_xnor, multiplexer_2to1, TristateBuffer
)
from nand_cpu.alu import half_adder, full_adder, ripple_carry_adder_8bit, ALU8
from nand_cpu.memory import DFlipFlop, Register8, ProgramCounter, Sram256
from nand_cpu.control_unit import ControlUnit, CO, MI, RO, II, CE, HLT, AO, EO, IO
from nand_cpu.assembler import assemble, disassemble, parse_int_literal
from nand_cpu.cpu import Cpu8Bit
from nand_cpu.display import decode_7segment, render_7segment_ascii


class TestDigitalLogicCpu(unittest.TestCase):

    # 1. Gate Level Logic Tests
    def test_nand_universal_truth_table(self):
        self.assertEqual(gate_nand(0, 0), 1)
        self.assertEqual(gate_nand(0, 1), 1)
        self.assertEqual(gate_nand(1, 0), 1)
        self.assertEqual(gate_nand(1, 1), 0)

    def test_derived_logic_gates(self):
        # NOT
        self.assertEqual(gate_not(0), 1)
        self.assertEqual(gate_not(1), 0)

        # AND
        self.assertEqual(gate_and(1, 1), 1)
        self.assertEqual(gate_and(1, 0), 0)

        # OR
        self.assertEqual(gate_or(0, 0), 0)
        self.assertEqual(gate_or(0, 1), 1)
        self.assertEqual(gate_or(1, 0), 1)

        # XOR
        self.assertEqual(gate_xor(0, 0), 0)
        self.assertEqual(gate_xor(0, 1), 1)
        self.assertEqual(gate_xor(1, 0), 1)
        self.assertEqual(gate_xor(1, 1), 0)

    def test_multiplexer_2to1(self):
        self.assertEqual(multiplexer_2to1(d0=1, d1=0, select=0), 1)
        self.assertEqual(multiplexer_2to1(d0=1, d1=0, select=1), 0)

    def test_tristate_buffer_isolation(self):
        # Enabled: passes data
        self.assertEqual(TristateBuffer.transfer(0xAB, enable=1), 0xAB)
        # Disabled: High-Impedance (None)
        self.assertIsNone(TristateBuffer.transfer(0xAB, enable=0))

    # 2. Arithmetic Logic Unit (ALU) Tests
    def test_half_and_full_adders(self):
        # Half adder
        s, c = half_adder(1, 1)
        self.assertEqual(s, 0)
        self.assertEqual(c, 1)

        # Full adder (1 + 1 + 1 = 3 -> sum=1, cout=1)
        s, c = full_adder(1, 1, 1)
        self.assertEqual(s, 1)
        self.assertEqual(c, 1)

    def test_ripple_carry_adder_8bit_addition(self):
        res, cout = ripple_carry_adder_8bit(45, 55, cin=0)
        self.assertEqual(res, 100)
        self.assertEqual(cout, 0)

    def test_ripple_carry_adder_8bit_overflow(self):
        res, cout = ripple_carry_adder_8bit(255, 1, cin=0)
        self.assertEqual(res, 0)
        self.assertEqual(cout, 1)

    def test_alu_subtraction_and_flags(self):
        res, z, c, n, v = ALU8.execute(50, 20, subtract=True)
        self.assertEqual(res, 30)
        self.assertEqual(z, 0)

        # Subtraction producing zero
        res0, z0, c0, n0, v0 = ALU8.execute(42, 42, subtract=True)
        self.assertEqual(res0, 0)
        self.assertEqual(z0, 1)

    def test_alu_bitwise_operations(self):
        # AND
        res, _, _, _, _ = ALU8.execute(0b1100, 0b1010, op=ALU8.OP_AND)
        self.assertEqual(res, 0b1000)

        # OR
        res, _, _, _, _ = ALU8.execute(0b1100, 0b1010, op=ALU8.OP_OR)
        self.assertEqual(res, 0b1110)

        # XOR
        res, _, _, _, _ = ALU8.execute(0b1100, 0b1010, op=ALU8.OP_XOR)
        self.assertEqual(res, 0b0110)

    def test_alu_shifts(self):
        # Shift Left
        res, _, cout, _, _ = ALU8.execute(0b10000001, 0, op=ALU8.OP_SHL)
        self.assertEqual(res, 0b00000010)
        self.assertEqual(cout, 1)

        # Shift Right
        res, _, cout, _, _ = ALU8.execute(0b00000011, 0, op=ALU8.OP_SHR)
        self.assertEqual(res, 0b00000001)
        self.assertEqual(cout, 1)

    # 3. Sequential Elements and Memory Tests
    def test_d_flip_flop_clocking(self):
        dff = DFlipFlop(initial_state=0)
        # No clock edge (clk=0)
        dff.tick(d=1, clk=0)
        self.assertEqual(dff.q, 0)

        # Rising edge (clk=1)
        dff.tick(d=1, clk=1)
        self.assertEqual(dff.q, 1)

    def test_register8_bus_transfer(self):
        reg = Register8()
        # Latch from bus
        reg.tick(bus_val=0x5A, load=1)
        self.assertEqual(reg.value, 0x5A)

        # Output to bus
        self.assertEqual(reg.read(enable_out=1), 0x5A)
        self.assertIsNone(reg.read(enable_out=0))

    def test_program_counter_stepping_and_jump(self):
        pc = ProgramCounter()
        self.assertEqual(pc.value, 0)

        # Count increment
        pc.tick(bus_val=None, count_enable=1, jump_load=0)
        self.assertEqual(pc.value, 1)

        # Jump load
        pc.tick(bus_val=0x0E, count_enable=0, jump_load=1)
        self.assertEqual(pc.value, 0x0E)

    def test_sram_read_write(self):
        sram = Sram256()
        sram.load_mar(0x10)
        sram.tick(bus_val=0x77, write_enable=1)

        # Read back onto bus
        val = sram.read(read_enable=1)
        self.assertEqual(val, 0x77)

    # 4. Control Unit and Assembler Tests
    def test_control_unit_fetch_cycle(self):
        cu = ControlUnit()
        # T0: CO | MI
        cw0 = cu.get_control_word(opcode=0, flag_z=0, flag_c=0)
        self.assertEqual(cw0, CO | MI)
        cu.step_t_state()

        # T1: RO | II | CE
        cw1 = cu.get_control_word(opcode=0, flag_z=0, flag_c=0)
        self.assertEqual(cw1, RO | II | CE)

    def test_assembler_instruction_encoding(self):
        src = """
        ; Simple test assembly
        LDI 5
        ADD 14
        OUT
        HLT
        """
        bin_data = assemble(src)
        self.assertEqual(len(bin_data), 4)
        self.assertEqual(bin_data[0], 0x55)  # LDI 5
        self.assertEqual(bin_data[1], 0x2E)  # ADD 14
        self.assertEqual(bin_data[2], 0xE0)  # OUT
        self.assertEqual(bin_data[3], 0xF0)  # HLT

    # 5. Full CPU Execution and Program Tests
    def test_cpu_program_addition(self):
        cpu = Cpu8Bit()
        # Program: LDI 7; STA 15; LDI 8; ADD 15; OUT; HLT
        src = """
        LDI 7
        STA 15
        LDI 8
        ADD 15
        OUT
        HLT
        """
        cpu.load_program(assemble(src))
        steps = cpu.run(max_micro_steps=200)

        self.assertTrue(cpu.is_halted)
        self.assertEqual(cpu.reg_a.value, 15)      # 7 + 8 = 15
        self.assertEqual(cpu.out_reg.value, 15)    # OUT value is 15
        self.assertGreater(steps, 0)

    def test_cpu_program_conditional_jump(self):
        cpu = Cpu8Bit()
        # Program: LDI 1; SUB 14; JZ target; LDI 99; HLT; target: LDI 42; OUT; HLT; val: DB 1
        src = """
        LDI 1
        SUB val
        JZ target
        LDI 99
        HLT
        target:
        LDI 5
        OUT
        HLT
        val:
        DB 1
        """
        cpu.load_program(assemble(src))
        cpu.run(max_micro_steps=200)

        self.assertTrue(cpu.is_halted)
        # Should have taken JZ target, setting output to 5 instead of 99
        self.assertEqual(cpu.out_reg.value, 5)

    def test_cpu_program_fibonacci_sequence(self):
        cpu = Cpu8Bit()
        # Calculate Fibonacci sequence numbers: 1, 1, 2, 3, 5, 8, 13
        src = """
        LDI 1
        STA num1
        STA num2
        loop:
        LDA num1
        ADD num2
        OUT
        STA temp
        LDA num2
        STA num1
        LDA temp
        STA num2
        JC end
        JMP loop
        end:
        HLT
        num1: DB 0
        num2: DB 0
        temp: DB 0
        """
        cpu.load_program(assemble(src))
        # Run loop for several iterations
        for _ in range(50):
            if cpu.is_halted:
                break
            cpu.step_instruction()

        # Output register should contain one of the Fibonacci numbers
        fib_numbers = {1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233}
        self.assertIn(cpu.out_reg.value, fib_numbers)

    # 7. Extended Polish & Hardening Tests
    def test_parse_int_literals(self):
        self.assertEqual(parse_int_literal("$1A"), 26)
        self.assertEqual(parse_int_literal("0x1A"), 26)
        self.assertEqual(parse_int_literal("%1101"), 13)
        self.assertEqual(parse_int_literal("0b1101"), 13)
        self.assertEqual(parse_int_literal("42"), 42)

    def test_disassembler_round_trip(self):
        src = "LDA 5\nADD 3\nOUT\nHLT"
        binary = assemble(src)
        dis = disassemble(binary)
        self.assertIn("LDA 5", dis)
        self.assertIn("ADD 3", dis)
        self.assertIn("OUT", dis)
        self.assertIn("HLT", dis)

    def test_cpu_program_countdown_jnz(self):
        cpu = Cpu8Bit()
        src = """
        LDI 3
        loop:
        OUT
        SUB one
        JNZ loop
        HLT
        one: DB 1
        """
        cpu.load_program(assemble(src))
        cpu.run(max_micro_steps=200)

        self.assertTrue(cpu.is_halted)
        # Final output before halt was 1 (when A=1, OUT 1, SUB 1 -> A=0, JNZ not taken, HLT)
        self.assertEqual(cpu.out_reg.value, 1)
        self.assertEqual(cpu.reg_a.value, 0)

    def test_cpu_program_jnc(self):
        cpu = Cpu8Bit()
        # LDI 5; ADD 5 (10, no carry C=0); JNC target; LDI 99; HLT; target: LDI 7; OUT; HLT
        src = """
        LDI 5
        ADD five
        JNC target
        LDI 99
        HLT
        target:
        LDI 7
        OUT
        HLT
        five: DB 5
        """
        cpu.load_program(assemble(src))
        cpu.run(max_micro_steps=200)
        self.assertTrue(cpu.is_halted)
        self.assertEqual(cpu.out_reg.value, 7)

    def test_assembler_unknown_instruction_raises(self):
        with self.assertRaises(ValueError):
            assemble("FOOBAR 123")

    def test_cpu_cmp_instruction(self):
        cpu = Cpu8Bit()
        src = """
        LDI 10
        CMP val
        HLT
        val: DB 10
        """
        cpu.load_program(assemble(src))
        cpu.run(max_micro_steps=50)

        self.assertTrue(cpu.is_halted)
        # Register A must remain 10 (CMP does not overwrite A)
        self.assertEqual(cpu.reg_a.value, 10)
        # Zero flag must be set because 10 - 10 == 0
        self.assertEqual(cpu.flag_z, 1)

    def test_cpu_bitwise_and_or_instructions(self):
        cpu = Cpu8Bit()
        src = """
        LDI 12
        AND mask
        OUT
        HLT
        mask: DB 10
        """
        # 12 (0b1100) AND 10 (0b1010) = 8 (0b1000)
        cpu.load_program(assemble(src))
        cpu.run(max_micro_steps=50)
        self.assertEqual(cpu.reg_a.value, 8)
        self.assertEqual(cpu.out_reg.value, 8)

        # Test OR instruction
        cpu.reset()
        src_or = """
        LDI 12
        OR mask
        OUT
        HLT
        mask: DB 3
        """
        # 12 (0b1100) OR 3 (0b0011) = 15 (0b1111)
        cpu.load_program(assemble(src_or))
        cpu.run(max_micro_steps=50)
        self.assertEqual(cpu.reg_a.value, 15)

    def test_hardware_bus_contention_detection(self):
        cpu = Cpu8Bit()
        # Fake control unit that asserts both Counter Out (CO) and RAM Out (RO) simultaneously
        class ContentionControlUnit(ControlUnit):
            def get_control_word(self, opcode: int, flag_z: int, flag_c: int) -> int:
                return CO | RO

        cpu.control_unit = ContentionControlUnit()
        with self.assertRaises(RuntimeError) as ctx:
            cpu.step()
        self.assertIn("Hardware Bus Contention Detected", str(ctx.exception))

    def test_export_microcode_rom(self):
        cpu = Cpu8Bit()
        rom_bytes = cpu.export_microcode_rom()
        # 512 address locations x 3 bytes per 24-bit word = 1536 bytes
        self.assertEqual(len(rom_bytes), 1536)
        # Address 0 (Z=0, C=0, op=0, T=0) should contain T0 fetch: CO | MI
        cw_t0 = rom_bytes[0] | (rom_bytes[1] << 8) | (rom_bytes[2] << 16)
        self.assertEqual(cw_t0, CO | MI)

    def test_decode_7segment_display(self):
        # Digit 0: a, b, c, d, e, f on (1, 1, 1, 1, 1, 1, 0)
        seg0 = decode_7segment(0)
        self.assertEqual(seg0, [1, 1, 1, 1, 1, 1, 0])
        # Digit 1: b, c on (0, 1, 1, 0, 0, 0, 0)
        seg1 = decode_7segment(1)
        self.assertEqual(seg1, [0, 1, 1, 0, 0, 0, 0])
        # Digit 8: all segments on
        seg8 = decode_7segment(8)
        self.assertEqual(seg8, [1, 1, 1, 1, 1, 1, 1])

    def test_render_7segment_ascii(self):
        ascii_art = render_7segment_ascii(0x42)
        lines = ascii_art.splitlines()
        self.assertEqual(len(lines), 3)


if __name__ == "__main__":
    unittest.main()

