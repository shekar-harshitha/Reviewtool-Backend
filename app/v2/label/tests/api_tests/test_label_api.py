import unittest
from logger import BaseLogger
import requests
import tests.constants as test_const
from config import Config
from tests.test_helper import (
    get_mongodb_client,
    get_auth,
)
from tests.setup_mock_data import (
    MockMetaData,
    setupMockData,
    tearDownMockData,
)
from bson import ObjectId


class TestLabelApi(unittest.TestCase):

    log = BaseLogger("Label API Tests")
    label_collection = test_const.COLLECTIONS['labels']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up Label API tests")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


    def test_get_labels(self):
        path = test_const.LABELS_PATHS['get_labels']
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        resp_labels = resp.json()['labels']
        resp_labels_ids = [l['Id'] for l in resp_labels]
        resp_labels_ids.sort()
        labels = self.mongodb_client[self.label_collection].find({})
        labels_ids = [str(l['_id']) for l in labels]
        labels_ids.sort()
        self.assertListEqual(resp_labels_ids,labels_ids)


    def test_get_label(self):
        label_id = self.mock_data.inserted_label_ids[0]
        label = self.mongodb_client[self.label_collection].find_one({'_id':label_id})
        path = test_const.LABELS_PATHS['get_label'].replace('<label_id>',str(label_id))
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        resp_label = resp.json()
        self.assertEqual(str(label['_id']),resp_label['Id'])
        self.assertEqual(label['label'],resp_label['label'])
        self.assertEqual(label['description'],resp_label['description'])


    def test_get_label_sad(self):
        label_id = ObjectId('1234'*6)
        path = test_const.LABELS_PATHS['get_label'].replace('<label_id>',str(label_id))
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertDictEqual({},resp.json())


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Label API tests")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()