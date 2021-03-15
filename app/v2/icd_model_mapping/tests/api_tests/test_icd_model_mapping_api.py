import unittest
from logger import BaseLogger
import requests
import tests.constants as test_const
import tests.test_data.test_data as test_data
from config import Config
from tests.test_helper import (
    get_mongodb_client,
    get_auth
)
from tests.setup_mock_data import (
    setupMockData,
    tearDownMockData,
    MockMetaData,
)
from parameterized import parameterized

class TestICDModelMappingApi(unittest.TestCase):

    log = BaseLogger("ICD Model Mapping API Tests")
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up ICD Model Mapping API tests")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


    @parameterized.expand(test_data.icd_get_queries)
    def test_get_icd_model_mappings(self,ok_resp, query):
        # assert expected status code...note: tied to data in dev database (need to update)
        # note api searches by id or year and icd code or year and description
        path = test_const.ICD_MODEL_MAPPING_PATHS['get_icd_model_mappings']
        resp = requests.get(url=test_const.HOST_SERVER+path,data=query,headers=self.user_auth)
        if ok_resp:
            self.assertEqual(200,resp.status_code)
            self.assertIsNotNone(resp.json()['Id'])
        else:
            self.assertNotEqual(200,resp.status_code)
        print(resp.json())


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down ICD Model Mapping API tests")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()