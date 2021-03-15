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
import v2.medical_record_status.constants as mut_const
from v2.medical_record_status.service import (
    generate_medical_record_status,
)


class TestMedicalRecordStatusService(unittest.TestCase):

    log = BaseLogger("Medical Record Status Service Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up medical record status service tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down medical record status service tests")


if __name__ == '__main__':
    unittest.main()