import unittest
from logger import BaseLogger
import requests
import tests.constants as test_const
from config import Config
from tests.test_helper import (
    get_mongodb_client,
    get_auth
)
from tests.setup_mock_data import (
    setupMockData,tearDownMockData
)
from parameterized import parameterized

class TestLoginConfigurationsApi(unittest.TestCase):

    log = BaseLogger("Login Configurations API Tests")
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()

    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up Attestation API tests")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.admin = cls.mock_data.qa_admin_user
        cls.coder = cls.mock_data.qa_coder_user
        cls.user_auth = get_auth(cls.admin['username'], cls.admin['password'])


    @parameterized.expand([
        ('admin'),
        ('coder'),
    ])
    def test_get_login_configurations(self, user_type):
        """
        Arrange:
            get user_id based on usertype
        Act:
            get login configurations
        Assert:
            assert that login configuration has the desired fields
        """
        if user_type == 'admin':
            user_id = str(self.admin['_id'])
        elif user_type == 'coder':
            user_id = str(self.coder['_id'])
        else:
            user_id = None
        path = test_const.LOGIN_CONFIGURATONS_PATHS['get_login_configuration'].replace('<user_id>',user_id)
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        fields = list(resp.json().keys())
        fields.sort()
        expected_fields = ['Colors', 'Configurations', 'Stages', 'Users', 'vrLabels']
        expected_fields.sort()
        self.assertEqual(fields,expected_fields)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Attestation API tests")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()