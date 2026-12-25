"""CLI smoke and adversarial regression tests for nand_cpu."""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nand_cpu.assembler import assemble
from nand_cpu.cli import FIB_PROGRAM
from nand_cpu.cpu import Cpu8Bit
from nand_cpu.memory import Sram256


class TestNandCpuCliAndHardening(unittest.TestCase):
    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        root = Path(__file__).resolve().parents[1]
        env = dict(os.environ)
        env["PYTHONPATH"] = str(root / "src")
        return subprocess.run(
            [sys.executable, "-m", "nand_cpu.cli", *args],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
        )

    def test_cli_runs_fibonacci_to_halt(self) -> None:
        proc = self._run_cli()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Halted: True", proc.stdout)
        self.assertIn("Final OUT: 233 (0xE9)", proc.stdout)

    def test_cli_rejects_non_positive_steps(self) -> None:
        proc = self._run_cli("--max-micro-steps", "0")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("--max-micro-steps", proc.stderr)

    def test_fib_program_fits_in_4bit_address_space_without_self_overwrite(self) -> None:
        program = assemble(FIB_PROGRAM, strict_bounds=True)
        self.assertLessEqual(len(program), 16)
        cpu = Cpu8Bit()
        cpu.load_program(program)
        first_instr = cpu.sram.memory[0]
        cpu.run(max_micro_steps=1200)
        self.assertTrue(cpu.is_halted)
        self.assertEqual(cpu.out_reg.value, 233)
        self.assertEqual(cpu.sram.memory[0], first_instr)

    def test_assembler_validation_guards(self) -> None:
        with self.assertRaises(ValueError):
            assemble("dup:\nNOP\ndup:\nHLT")
        with self.assertRaises(ValueError):
            assemble("DB")
        with self.assertRaises(ValueError):
            assemble("LDA")
        with self.assertRaises(ValueError):
            assemble("LDA 16", strict_bounds=True)
        with self.assertRaises(ValueError):
            assemble("DB 256", strict_bounds=True)
        with self.assertRaises(ValueError):
            assemble(":\nHLT")

    def test_sram_and_cpu_bounds_guards(self) -> None:
        sram = Sram256()
        with self.assertRaises(ValueError):
            sram.load_binary(b"\x01", offset=-1)
        with self.assertRaises(ValueError):
            sram.load_binary(b"\x00" * 10, offset=250)
        cpu = Cpu8Bit()
        with self.assertRaises(ValueError):
            cpu.run(max_micro_steps=-5)
