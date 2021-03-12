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
import login_configurations.constants as mut_const
from login_configurations.views import (
    get_users,
)


class TestLoginConfigurationsViews(unittest.TestCase):

    log = BaseLogger("Login Configurations Views Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up login configurations views tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down login configurations views tests")



if __name__ == '__main__':
    unittest.main()