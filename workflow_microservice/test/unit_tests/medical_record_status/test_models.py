import unittest
import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
import mongomock
# system under test imports
from config import Config
from test.test_helper import set_logger

sut_config = Config()
import constants as sut_const
import app.medical_record_status.constants as mut_const
from app.medical_record_status.models import (
    generate_medical_record_status_dao,
)


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('app.medical_record_status.models.db',mongodb_client)
class TestMedicalRecordStatusModels(unittest.TestCase):

    log = set_logger("Medical Record Status Models Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up medical record status models tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down medical record status models tests")



if __name__ == '__main__':
    unittest.main()