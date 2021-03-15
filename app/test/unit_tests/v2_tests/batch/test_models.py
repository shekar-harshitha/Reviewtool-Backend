import unittest
from logger import BaseLogger
import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
import mongomock
# system under test imports
from config import Config
sut_config = Config()
import constants as sut_const
import v2.batch.constants as mut_const
from v2.batch.models import (
    generate_batch,
)


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('v2.batch.models.db',mongodb_client)
class TestBatchModels(unittest.TestCase):

    log = BaseLogger("Batch Models Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up batch models tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down batch models tests")



if __name__ == '__main__':
    unittest.main()