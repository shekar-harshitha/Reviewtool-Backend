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
    generate_reject_report, create_batch_reports_if_not_present,
)


class TestReportingService(unittest.TestCase):

    log = set_logger("Reporting Service Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up reporting service tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass

    def test_create_batch_reports_if_not_present_batch_id(self):
        # arrange
        batch_id = '606b8feeead39097a5255cfd'
        # act
        create_batch_reports_if_not_present(batch_id=batch_id)

    def test_create_batch_reports_if_not_present_medical_record_id(self):
        # arrange
        medical_record_id = '606b944bead39097a5255d0f'
        # act
        create_batch_reports_if_not_present(medical_record_id=medical_record_id)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down reporting service tests")


if __name__ == '__main__':
    unittest.main()