"""Unit tests for the XML output serializer."""

import unittest
import xml.etree.ElementTree as element_tree

from src.xml_serializer import serialize_to_xml


FIRST_ITEM = 0
SECOND_ITEM = 1
EXPECTED_TWO = 2


class TestXmlSerializer(unittest.TestCase):
    """Tests for converting evaluated values into formatted XML."""

    def test_empty_values_serialize_to_empty_config(self) -> None:
        """Empty value list produces an XML document with empty config."""
        xml_text = serialize_to_xml([])
        self.assertTrue(
            xml_text.startswith('<?xml version="1.0" encoding="utf-8"?>')
        )
        root = element_tree.fromstring(xml_text)
        self.assertEqual(root.tag, "config")
        self.assertEqual(len(list(root)), 0)

    def test_nested_arrays_and_numbers(self) -> None:
        """Numbers and nested arrays map to expected XML hierarchy."""
        xml_text = serialize_to_xml([150.0, [20.0, [], [-3.5]]])
        root = element_tree.fromstring(xml_text)
        children = list(root)
        self.assertEqual(len(children), EXPECTED_TWO)
        self.assertEqual(children[FIRST_ITEM].tag, "number")
        self.assertEqual(children[FIRST_ITEM].text, "150.0")
        outer_array = children[SECOND_ITEM]
        self.assertEqual(outer_array.tag, "array")
        nested = list(outer_array)
        self.assertEqual(nested[FIRST_ITEM].text, "20.0")
        self.assertEqual(nested[SECOND_ITEM].tag, "array")
        self.assertEqual(len(list(nested[SECOND_ITEM])), 0)


if __name__ == "__main__":
    unittest.main()
