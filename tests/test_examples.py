"""Tests verifying all three domain-specific configuration examples."""

import os
import unittest
import xml.etree.ElementTree as element_tree

from src.main import translate_text


EXAMPLES_DIR = "examples"
EXPECTED_PLANETS = 3
EXPECTED_EQ_ROOT_ITEMS = 2
EXPECTED_EQ_BANDS = 5
EXPECTED_CHEM_ITEMS = 3


def _load_example(filename: str) -> str:
    """Read an example configuration file as UTF-8 text."""
    path = os.path.join(EXAMPLES_DIR, filename)
    with open(path, "r", encoding="utf-8") as file_handle:
        return file_handle.read()


class TestDomainExamples(unittest.TestCase):
    """Tests translating and validating all domain example configs."""

    def test_astronomy_orbits_example(self) -> None:
        """Astronomy example translates into three planetary orbit arrays."""
        xml_text = translate_text(_load_example("astronomy_orbits.cfg"))
        root = element_tree.fromstring(xml_text)
        planets = root.findall("./array/array")
        self.assertEqual(len(planets), EXPECTED_PLANETS)
        earth_values = [elem.text for elem in planets[1].findall("number")]
        self.assertEqual(earth_values, ["149600000.0", "0.0167", "365.25"])

    def test_audio_equalizer_example(self) -> None:
        """Audio equalizer example produces bands and compressor settings."""
        xml_text = translate_text(_load_example("audio_equalizer.cfg"))
        root = element_tree.fromstring(xml_text)
        outer = root.findall("./array/array")
        self.assertEqual(len(outer), EXPECTED_EQ_ROOT_ITEMS)
        bands = outer[0].findall("./array")
        self.assertEqual(len(bands), EXPECTED_EQ_BANDS)
        compressor = [elem.text for elem in outer[1].findall("number")]
        self.assertEqual(compressor, ["-18.0", "4.0", "0.005"])

    def test_chemistry_constants_example(self) -> None:
        """Chemistry example translates molarities, enthalpy, and matrix."""
        xml_text = translate_text(_load_example("chemistry_constants.cfg"))
        root = element_tree.fromstring(xml_text)
        top_array = root.find("./array")
        self.assertIsNotNone(top_array)
        self.assertEqual(len(list(top_array)), EXPECTED_CHEM_ITEMS)
        enthalpy = top_array.find("./number")
        self.assertEqual(enthalpy.text, "-45200.0")


if __name__ == "__main__":
    unittest.main()
