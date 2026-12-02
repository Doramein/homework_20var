"""XML serializer for evaluated Variant 20 configuration values."""

import xml.etree.ElementTree as element_tree

from src.parser import ConfigValue


ROOT_TAG = "config"
ARRAY_TAG = "array"
NUMBER_TAG = "number"
XML_INDENT = "  "
XML_DECLARATION = '<?xml version="1.0" encoding="utf-8"?>\n'


def _append_value(parent: element_tree.Element, value: ConfigValue) -> None:
    """Append a single configuration value as an XML child element."""
    if isinstance(value, list):
        array_elem = element_tree.SubElement(parent, ARRAY_TAG)
        for item in value:
            _append_value(array_elem, item)
        return
    number_elem = element_tree.SubElement(parent, NUMBER_TAG)
    number_elem.text = str(value)


def serialize_to_xml(values: list[ConfigValue]) -> str:
    """Serialize evaluated configuration values into a formatted XML string."""
    root = element_tree.Element(ROOT_TAG)
    for value in values:
        _append_value(root, value)
    element_tree.indent(root, space=XML_INDENT)
    body = element_tree.tostring(root, encoding="unicode")
    return f"{XML_DECLARATION}{body}\n"
