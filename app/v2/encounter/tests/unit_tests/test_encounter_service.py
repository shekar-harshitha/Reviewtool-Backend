# -*- coding: utf-8 -*-
"""v2.encounter.tests.unit_tests.test_encounter_service.py

Test for encounter service.py module
"""
import unittest
from unittest.mock import patch
from logger import BaseLogger
from parameterized import parameterized

# services
from v2.encounter.service import (
    string_to_date_parser, remove_non_alphabetic_chars_from_string)

# test data
from v2.encounter.tests.unit_tests.test_data import test_dates, test_strings

mock_logger = BaseLogger("Workflow - Encounter V2")


@patch('v2.encounter.service.encounter_v2_logger', mock_logger)
class TestEncounterServices(unittest.TestCase):
    """
    Unit tests for the encounter services.py file
    """

    def setUp(self):
        """
        Set up BaseLogger for testing
        """
        self.log = BaseLogger("Testing")
        self.log.info("setting up encounter service tests")

    @parameterized.expand(test_dates)
    def test_string_to_date_parser(self, test_date, expected_result):
        """
        Testing v2.encounter.service.string_to_date_parser
        """
        self.log.info(f"Testing with string: {test_date} and expected result: {expected_result}")
        ret = string_to_date_parser(test_date)
        self.assertEqual(expected_result, ret)

    @parameterized.expand(test_strings)
    def test_remove_non_alphabetic_chars_from_string(self, test_string, expected_result):
        """
        Testing v2.encounter.service.remove_non_alphabetic_chars_from_string
        """
        self.log.info(f"Testing with string: {test_string} and expected result: {expected_result}")
        ret = remove_non_alphabetic_chars_from_string(test_string)
        self.assertEqual(expected_result, ret)

    def tearDown(self):
        """
        Clean up after unit test.
        """
        self.log.info("tearing down batch status service tests")


if __name__ == '__main__':
    unittest.main()
