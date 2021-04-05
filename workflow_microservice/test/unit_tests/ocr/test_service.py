import unittest
import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
# system under test imports
from config import Config
from test.test_helper import set_logger

sut_config = Config()
import constants as sut_const
import app.ocr.constants as mut_const
from app.ocr.service import (
    generate_ocr_page,
)


class TestOCRService(unittest.TestCase):

    log = set_logger("OCR Service Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up OCR service tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down OCR service tests")


if __name__ == '__main__':
    unittest.main()