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
import login_configurations.constants as mut_const
from login_configurations.models import (
    get_all_users,
)


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('login_configurations.models.microservice_db',mongodb_client)
class TestLoginConfigurationsModels(unittest.TestCase):

    log = BaseLogger("Login Configurations Models Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up login configurations models tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down login configurations models tests")



if __name__ == '__main__':
    unittest.main()