import unittest
from unittest.mock import patch
import mongomock
# system under test imports
from config import Config
from test.test_helper import set_logger

sut_config = Config()

#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('app.login_configurations.models.microservice_db',mongodb_client)
class TestLoginConfigurationsModels(unittest.TestCase):

    log = set_logger("Login Configurations Models Tests")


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