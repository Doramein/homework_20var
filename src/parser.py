"""Syntax parser and translation-time evaluator for Variant 20 language."""

import copy
import math
from dataclasses import dataclass
from typing import Any, Union

from pyparsing import (
    DelimitedList,
    Forward,
    Group,
    Literal,
    Optional as optional_elem,
    ParseBaseException,
    ParseResults,
    ParserElement,
    Regex,
    Suppress,
    ZeroOrMore,
)

from src.errors import ConfigSemanticError, ConfigSyntaxError


NUMBER_PATTERN = r"[+-]?\d+\.?\d*[eE][+-]?\d+(?![_a-zA-Z0-9.+-])"
NAME_PATTERN = r"[_a-zA-Z][_a-zA-Z0-9]*"
SINGLE_COMMENT_PATTERN = r"![^\n]*"
MULTI_COMMENT_PATTERN = r"\{[^}]*\}"
FIRST_INDEX = 0
SECOND_INDEX = 1


class StatementNode:
    """Base AST node for top-level configuration statements."""


class AstNode(StatementNode):
    """Base AST node for evaluable configuration value expressions."""


@dataclass(frozen=True)
class NumberNode(AstNode):
    """AST node representing a floating-point scientific number literal."""

    value: float


@dataclass(frozen=True)
class ArrayNode(AstNode):
    """AST node representing an ordered array of value nodes."""

    items: tuple[AstNode, ...]


@dataclass(frozen=True)
class ConstRefNode(AstNode):
    """AST node representing a translation-time constant evaluation."""

    name: str


@dataclass(frozen=True)
class ConstDeclNode(StatementNode):
    """AST node representing a translation-time constant declaration."""

    name: str
    value: AstNode


def _make_number(tokens: ParseResults) -> NumberNode:
    """Convert matched numeric token into a validated NumberNode."""
    raw = tokens[FIRST_INDEX]
    parsed = float(raw)
    if not math.isfinite(parsed):
        raise ConfigSyntaxError(f"Numeric literal out of range: {raw}")
    return NumberNode(value=parsed)


def _make_const_ref(tokens: ParseResults) -> ConstRefNode:
    """Convert matched constant reference tokens into a ConstRefNode."""
    return ConstRefNode(name=tokens[FIRST_INDEX])


def _make_array(tokens: ParseResults) -> ArrayNode:
    """Convert matched array group tokens into an ArrayNode."""
    items = tuple(tokens[FIRST_INDEX])
    return ArrayNode(items=items)


def _make_const_decl(tokens: ParseResults) -> ConstDeclNode:
    """Convert matched constant declaration tokens into a ConstDeclNode."""
    return ConstDeclNode(name=tokens[FIRST_INDEX], value=tokens[SECOND_INDEX])


def build_grammar() -> ParserElement:
    """Build and return the pyparsing grammar for Variant 20 language."""
    number = Regex(NUMBER_PATTERN).set_parse_action(_make_number)
    number.set_name("number")

    identifier = Regex(NAME_PATTERN)
    identifier.set_name("identifier")

    value = Forward()
    const_ref = (
        Suppress(Literal(".[")) - identifier - Suppress(Literal("]."))
    ).set_parse_action(_make_const_ref)
    const_ref.set_name("constant reference")

    array = Group(
        Suppress(Literal("("))
        - optional_elem(DelimitedList(value, delim=","))
        - Suppress(Literal(")"))
    ).set_parse_action(_make_array)
    array.set_name("array")

    value <<= number | array | const_ref
    value.set_name("value")

    const_decl = (
        identifier + Suppress(Literal("=")) - value
    ).set_parse_action(_make_const_decl)
    const_decl.set_name("constant declaration")

    program = ZeroOrMore(const_decl | value)
    program.ignore(Regex(SINGLE_COMMENT_PATTERN))
    program.ignore(Regex(MULTI_COMMENT_PATTERN))
    return program


def parse_ast(source: str) -> list[StatementNode]:
    """Parse input configuration text into a list of AST statements."""
    grammar = build_grammar()
    try:
        parsed = grammar.parse_string(source, parse_all=True)
    except ParseBaseException as err:
        raise ConfigSyntaxError(
            err.msg, line=err.lineno, column=err.col
        ) from err
    return list(parsed)


def evaluate_node(
    node: AstNode, constants: dict[str, Union[float, list[Any]]]
) -> Union[float, list[Any]]:
    """Evaluate an AST value node using defined translation constants."""
    if isinstance(node, NumberNode):
        return node.value
    if isinstance(node, ArrayNode):
        return [evaluate_node(item, constants) for item in node.items]
    if isinstance(node, ConstRefNode):
        if node.name not in constants:
            raise ConfigSemanticError(f"Undefined constant '{node.name}'")
        return copy.deepcopy(constants[node.name])
    raise ConfigSemanticError(f"Unsupported AST node: {type(node).__name__}")


def evaluate_statements(
    statements: list[StatementNode],
) -> list[Union[float, list[Any]]]:
    """Evaluate parsed statements into top-level configuration values."""
    constants: dict[str, Union[float, list[Any]]] = {}
    values: list[Union[float, list[Any]]] = []
    for stmt in statements:
        if isinstance(stmt, ConstDeclNode):
            if stmt.name in constants:
                raise ConfigSemanticError(
                    f"Duplicate constant declaration '{stmt.name}'"
                )
            constants[stmt.name] = evaluate_node(stmt.value, constants)
        elif isinstance(stmt, AstNode):
            values.append(evaluate_node(stmt, constants))
    return values


def translate_source(source: str) -> list[Union[float, list[Any]]]:
    """Parse and evaluate configuration source text into Python values."""
    statements = parse_ast(source)
    return evaluate_statements(statements)
