"""Unit tests for the Variant 20 configuration parser and evaluator."""

import unittest

from src.errors import ConfigSemanticError, ConfigSyntaxError
from src.parser import translate_source


class TestParserNumbersAndComments(unittest.TestCase):
    """Tests for scientific number literals and comment handling."""

    def test_scientific_number_formats(self) -> None:
        """All valid scientific number variants parse into floats."""
        source = (
            "1e2\n"
            "+3e+1\n"
            "-4e-1\n"
            "2.5E2\n"
            "7.e-1\n"
            "-0.25E+2\n"
        )
        expected = [100.0, 30.0, -0.4, 250.0, 0.7, -25.0]
        self.assertEqual(translate_source(source), expected)

    def test_single_and_multiline_comments(self) -> None:
        """Single-line and multi-line comments are ignored everywhere."""
        source = (
            "! leading single-line comment with { brace\n"
            "{\n"
            "  multi-line comment\n"
            "  ! nested marker\n"
            "}\n"
            "1.5e2 ! trailing comment\n"
            "({ inline } 2.e1, ! inner\n"
            "3e0)\n"
        )
        self.assertEqual(translate_source(source), [150.0, [20.0, 3.0]])

    def test_empty_input(self) -> None:
        """Empty input or comments-only input produces an empty list."""
        self.assertEqual(translate_source(""), [])
        self.assertEqual(translate_source("! only comment\n{ block }"), [])


class TestParserArraysAndConstants(unittest.TestCase):
    """Tests for nested arrays and translation-time constants."""

    def test_empty_single_and_nested_arrays(self) -> None:
        """Arrays support empty, single, flat, and deep nesting."""
        source = (
            "()\n"
            "(1e0)\n"
            "(1e0, (2e0, (3e0, 4e0)), ())\n"
        )
        expected = [[], [1.0], [1.0, [2.0, [3.0, 4.0]], []]]
        self.assertEqual(translate_source(source), expected)

    def test_constant_declaration_and_evaluation(self) -> None:
        """Constants bind values and expand at translation time."""
        source = (
            "_base_0 = 2.5e1\n"
            "A_pair = (.[_base_0]., -1e0)\n"
            "(.[A_pair]., .[A_pair].)\n"
        )
        expected = [[[25.0, -1.0], [25.0, -1.0]]]
        self.assertEqual(translate_source(source), expected)

    def test_constant_isolation_with_comments(self) -> None:
        """Constant references accept internal comments and copy values."""
        source = (
            "vec = (1e1, 2e1)\n"
            ".[ ! comment inside ref\n"
            "   vec\n"
            "].\n"
            "(.[{ block } vec].)\n"
        )
        expected = [[10.0, 20.0], [[10.0, 20.0]]]
        self.assertEqual(translate_source(source), expected)


class TestParserErrors(unittest.TestCase):
    """Tests for syntax and semantic error reporting."""

    def test_invalid_numbers_raise_syntax_error(self) -> None:
        """Non-scientific numbers and malformed suffixes raise syntax errors."""
        invalid_inputs = [
            "123",
            "3.14",
            ".5e2",
            "1e5abc",
            "1e5.2",
            "1e0-1e0",
            "1e0+1e0",
            "1e500",
        ]
        for text in invalid_inputs:
            with self.subTest(text=text):
                with self.assertRaises(ConfigSyntaxError):
                    translate_source(text)

    def test_invalid_structures_raise_syntax_error(self) -> None:
        """Malformed arrays, comments, and declarations fail cleanly."""
        invalid_inputs = [
            "(1e0, )",
            "(1e0",
            "{ unclosed comment",
            "x =",
            "1bad = 1e0",
            ".[123].",
            ".[x",
            "unknown_name",
        ]
        for text in invalid_inputs:
            with self.subTest(text=text):
                with self.assertRaises(ConfigSyntaxError):
                    translate_source(text)

    def test_undefined_and_duplicate_constants(self) -> None:
        """Undefined, forward-used, and duplicate constants fail."""
        with self.assertRaises(ConfigSemanticError):
            translate_source(".[missing].")
        with self.assertRaises(ConfigSemanticError):
            translate_source(".[later].\nlater = 1e0")
        with self.assertRaises(ConfigSemanticError):
            translate_source("x = 1e0\nx = 2e0\n.[x].")


if __name__ == "__main__":
    unittest.main()
