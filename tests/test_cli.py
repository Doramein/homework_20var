"""Integration tests for the stdin-to-stdout CLI entrypoint."""

import io
import subprocess
import sys
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as element_tree

from src.main import EXIT_FAILURE, EXIT_SUCCESS, main


FIRST_INDEX = 0


class TestCli(unittest.TestCase):
    """Tests for CLI standard input/output and error exit codes."""

    def test_main_reads_stdin_and_writes_xml(self) -> None:
        """CLI translates valid stdin configuration and returns zero."""
        stdin_buf = io.StringIO("k = 2.0e1\n(.[k]., 5.e-1)\n")
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        with (
            patch("sys.stdin", stdin_buf),
            patch("sys.stdout", stdout_buf),
            patch("sys.stderr", stderr_buf),
        ):
            code = main([])
        self.assertEqual(code, EXIT_SUCCESS)
        self.assertEqual(stderr_buf.getvalue(), "")
        root = element_tree.fromstring(stdout_buf.getvalue())
        numbers = [elem.text for elem in root.findall("./array/number")]
        self.assertEqual(numbers, ["20.0", "0.5"])

    def test_main_reports_syntax_and_semantic_errors(self) -> None:
        """CLI writes errors to stderr and returns non-zero on failure."""
        for bad_input in ("123", ".[missing]."):
            with self.subTest(bad_input=bad_input):
                stdout_buf = io.StringIO()
                stderr_buf = io.StringIO()
                with (
                    patch("sys.stdin", io.StringIO(bad_input)),
                    patch("sys.stdout", stdout_buf),
                    patch("sys.stderr", stderr_buf),
                ):
                    code = main([])
                self.assertEqual(code, EXIT_FAILURE)
                self.assertEqual(stdout_buf.getvalue(), "")
                self.assertTrue(len(stderr_buf.getvalue()) > FIRST_INDEX)

    def test_subprocess_cli_execution(self) -> None:
        """Running python -m src.main as subprocess handles stdin/stdout."""
        proc = subprocess.run(
            [sys.executable, "-m", "src.main"],
            input="val = 1.e3\n.[val].\n",
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(proc.returncode, EXIT_SUCCESS)
        root = element_tree.fromstring(proc.stdout)
        self.assertEqual(root.find("./number").text, "1000.0")


if __name__ == "__main__":
    unittest.main()
