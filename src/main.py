"""CLI entrypoint for the Variant 20 configuration language translator.

Reads configuration text from standard input, translates it using pyparsing,
and writes well-formed XML output to standard output.
"""

import argparse
import os
import sys
from typing import Optional

_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from src.errors import ConfigError
from src.parser import translate_source
from src.xml_serializer import serialize_to_xml


EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def build_arg_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    return argparse.ArgumentParser(
        description=(
            "Translate Variant 20 configuration language from stdin to XML."
        )
    )


def translate_text(source: str) -> str:
    """Translate configuration language source text into an XML string."""
    values = translate_source(source)
    return serialize_to_xml(values)


def main(argv: Optional[list[str]] = None) -> int:
    """Run the CLI translator reading stdin and writing XML to stdout."""
    parser = build_arg_parser()
    parser.parse_args(argv)
    source = sys.stdin.read()
    try:
        xml_output = translate_text(source)
    except ConfigError as err:
        sys.stderr.write(f"{err}\n")
        return EXIT_FAILURE
    sys.stdout.write(xml_output)
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
