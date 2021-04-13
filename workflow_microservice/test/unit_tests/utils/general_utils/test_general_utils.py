import unittest
from parameterized import parameterized
from app.utils.general_utils.general_utils import string_to_date_parser, remove_non_alphabetic_chars_from_string, \
    human_name_parser
from config import Config
from test.test_helper import (
    set_logger
)
from test.unit_tests.utils.general_utils.test_data import (
    test_strings, test_dates, test_names
)


class TestGeneralUtils(unittest.TestCase):

    log = set_logger("General Utils Tests")
    sut_config = Config()


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up general utils tests")


    @parameterized.expand(test_dates)
    def test_string_to_date_parser(self, test_date, expected_result):
        """
        Testing app.encounter.service.string_to_date_parser
        """
        self.log.info(f"Testing with string: {test_date} and expected result: {expected_result}")
        ret = string_to_date_parser(test_date)
        self.assertEqual(expected_result, ret)


    @parameterized.expand(test_strings)
    def test_remove_non_alphabetic_chars_from_string(self, test_string, expected_result):
        """
        Testing app.encounter.service.remove_non_alphabetic_chars_from_string
        """
        self.log.info(f"Testing with string: {test_string} and expected result: {expected_result}")
        ret = remove_non_alphabetic_chars_from_string(test_string)
        self.assertEqual(expected_result, ret)


    @parameterized.expand(test_names)
    def test_human_name_parser(self, test_string, expected_result):
        """
        Testing app.encounter.service.remove_non_alphabetic_chars_from_string
        """
        self.log.info(f"Testing with string: {test_string} and expected result: {expected_result}")
        ret = human_name_parser(test_string)
        self.assertEqual(expected_result, ret)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down general utils tests")


if __name__ == '__main__':
    unittest.main()