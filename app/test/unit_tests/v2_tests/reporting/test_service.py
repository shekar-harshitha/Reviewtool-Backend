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
import v2.reporting.constants as mut_const
from v2.reporting.service import (
    generate_reject_report,
)


class TestReportingService(unittest.TestCase):

    log = BaseLogger("Reporting Service Tests")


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