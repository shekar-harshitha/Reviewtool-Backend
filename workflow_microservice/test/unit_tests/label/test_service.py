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
import app.label.constants as mut_const
from app.label.service import (
    generate_label,
)


class TestLabelService(unittest.TestCase):

    log = set_logger("Label Service Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up label service tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down label service tests")


if __name__ == '__main__':
    unittest.main()