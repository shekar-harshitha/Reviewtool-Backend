import unittest
import requests
import test.constants as test_const
import test.test_data as test_data
from config import Config
from test.test_helper import (
    get_mongodb_client,
    get_auth, set_logger, camel_to_snake_obj
)
from test.setup_mock_data import (
    setupMockData,
    tearDownMockData,
    MockMetaData,
)
from parameterized import parameterized

class TestICDModelMappingApi(unittest.TestCase):

    log = set_logger("ICD Model Mapping API Tests")
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up ICD Model Mapping API test")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


    @parameterized.expand([
        (False, {}),
        (False, {'plan': 'Commercial', 'year': '2016'}),
        (True, {'plan': 'Commercial', 'year': '2021', 'icdCode': 'A0101'}),
        (True, {'plan': 'MA', 'year': '2016', 'icdCode': 'A267'}),
        (True, {'plan': 'Commercial', 'year': '2021', 'description': 'Typhoid fever with heart involvement'}),
        (True, {'plan': 'Commercial', 'year': '2021', 'icdCode': 'A0104', 'description': 'Typhoid arthritis'}),
        (True, {'plan': 'Commercial', 'year': '2021', 'icdCode': 'A0104', 'description': 'Typhoid arthritis'}),
        (False, {'plan': 'Commercial', 'year': '2017', 'description': 'Not Typhoid'}),
    ])
    def test_get_icd_model_mappings(self, ok_resp, query):
        # assert expected status code...note: tied to data in dev database (need to update)
        # note api searches by id or year and icd code or year and description
        if 'Id' in query.keys():
            q2 = query.copy()
            del q2['Id']
            q2 = camel_to_snake_obj(q2)
            item = self.mongodb_client[test_const.COLLECTIONS['icd_model_mapping']].find_one(q2)
            query['Id'] = str(item['_id'])
        path = test_const.ICD_MODEL_MAPPING_PATHS['get_icd_model_mappings']
        resp = requests.get(url=test_const.HOST_SERVER+path, data=query, headers=self.user_auth)
        if ok_resp:
            self.assertEqual(200,resp.status_code)
            self.assertIsNotNone(resp.json()['Id'])
        else:
            self.assertNotEqual(200,resp.status_code)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down ICD Model Mapping API test")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()