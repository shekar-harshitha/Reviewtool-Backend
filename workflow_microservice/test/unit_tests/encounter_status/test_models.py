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
import app.encounter_status.constants as mut_const
from app.encounter_status.models import (
    generate_encounter_state_history_dao,
)


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('app.encounter_status.models.db',mongodb_client)
class TestEncounterStatusModels(unittest.TestCase):

    log = set_logger("Encounter Status Models Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up encounter status models tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down encounter status models tests")



if __name__ == '__main__':
    unittest.main()