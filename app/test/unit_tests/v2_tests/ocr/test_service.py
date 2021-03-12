import unittest
from logger import BaseLogger
import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
# system under test imports
from config import Config
sut_config = Config()
import constants as sut_const
import v2.ocr.constants as mut_const
from v2.ocr.service import (
    generate_ocr_page,
)


class TestOCRService(unittest.TestCase):

    log = BaseLogger("OCR Service Tests")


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