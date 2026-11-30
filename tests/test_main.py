"""Tests for the menu's input handling in src/main.py."""

import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import main

OPTIONS = ["Comedy", "Drama", "Romance"]


def answer(function, *replies):
    """Call function with simulated keyboard input and hide what it prints."""
    with patch("builtins.input", side_effect=replies), \
            contextlib.redirect_stdout(io.StringIO()):
        return function()


class InputTests(unittest.TestCase):
    def test_parse_selection_accepts_numbers_and_names(self):
        self.assertEqual(main.parse_selection("1, drama", OPTIONS), (["Comedy", "Drama"], []))

    def test_parse_selection_ignores_duplicates_and_blanks(self):
        self.assertEqual(main.parse_selection("1,,Comedy,", OPTIONS), (["Comedy"], []))

    def test_parse_selection_reports_invalid_entries(self):
        self.assertEqual(main.parse_selection("0, 4, Opera, 2", OPTIONS),
                         (["Drama"], ["0", "4", "Opera"]))

    def test_list_asks_again_until_valid(self):
        self.assertEqual(answer(lambda: main.ask_from_list("Q", OPTIONS), "", "9", "3"), ["Romance"])

    def test_optional_list_can_be_skipped(self):
        self.assertEqual(answer(lambda: main.ask_from_list("Q", OPTIONS, required=False), ""), [])

    def test_one_from_list_rejects_several(self):
        self.assertEqual(answer(lambda: main.ask_one_from_list("Q", OPTIONS), "1,2", "", "drama"), "Drama")

    def test_yes_no(self):
        self.assertTrue(answer(lambda: main.ask_yes_no("Q"), "maybe", "Y"))
        self.assertFalse(answer(lambda: main.ask_yes_no("Q"), "no"))

    def test_content_type(self):
        self.assertEqual(answer(main.ask_content_type, "x", "2"), "TV Show")
        self.assertIsNone(answer(main.ask_content_type, "3"))

    def test_year_range(self):
        self.assertEqual(answer(main.ask_year_range, "abc", "2018", ""), (2018, None))
        self.assertEqual(answer(main.ask_year_range, "2020", "2010", "2010", "2020"), (2010, 2020))


if __name__ == "__main__":
    unittest.main()
