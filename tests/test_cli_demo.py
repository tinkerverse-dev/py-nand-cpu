"""CLI smoke test executing assembled Fibonacci machine code on Cpu8Bit."""

import subprocess
import sys
import unittest
from pathlib import Path


class TestNandCpuCli(unittest.TestCase):
    def test_cli_runs_fibonacci_to_halt(self) -> None:
        root = Path(__file__).resolve().parents[1]
        proc = subprocess.run(
            [sys.executable, "-m", "nand_cpu.cli"],
            cwd=root,
            env={"PYTHONPATH": str(root / "src")},
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Halted: True", proc.stdout)
        self.assertIn("Final OUT: 233", proc.stdout)
