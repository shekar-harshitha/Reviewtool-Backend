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
import app.reporting.constants as mut_const
from app.reporting.service import (
    generate_reject_report,
)


class TestReportingService(unittest.TestCase):

    log = set_logger("Reporting Service Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up reporting service tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down reporting service tests")


if __name__ == '__main__':
    unittest.main()