import unittest
from logger import BaseLogger
import test.constants as tc
from config import Config
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
from test.test_helper import (
    get_encrypted_password, check_password_hash
)
from parameterized import parameterized
import mongomock
from unittest.mock import patch, Mock

from authentication.models import (
    login_user, get_user, get_user_v2, create_dict, response_user, get_users, update_user_password_email
)
import constants as sut_const
import authentication.constants as mut_const


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('authentication.models.microservice_db',mongodb_client)
class TestAuthenticationModels(unittest.TestCase):

    log = BaseLogger("Authentication Models Tests")
    users_collection = tc.COLLECTIONS['users']
    sut_config = Config()


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication models tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication models tests")



if __name__ == '__main__':
    unittest.main()