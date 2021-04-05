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
import app.label.constants as mut_const
from app.label.models import (
    generate_label,
)


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('app.label.models.db',mongodb_client)
class TestLabelModels(unittest.TestCase):

    log = set_logger("Label Models Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up label models tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down label models tests")



if __name__ == '__main__':
    unittest.main()