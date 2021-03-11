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
    MockMetaData,
    setupMockData,
    tearDownMockData
)
from bson.json_util import dumps


class TestBatchStatusApi(unittest.TestCase):

    log = BaseLogger("Batch Status API Tests")
    batch_status_collection = test_const.COLLECTIONS['batch_status']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up Batch Status API tests")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


    def test_get_batch_status(self):
        # returns batch with latest state history
        # we expect latest state history to be last item in list
        batch_id = self.mock_data.inserted_batch_id
        path = test_const.BATCH_STATUS_PATHS['get_batch_status'].replace('<batch_id>',str(batch_id))
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        resp_batch_status = resp.json()['batchStatus']
        batch_status = self.mongodb_client[self.batch_status_collection].find_one({'batch_id':batch_id})
        self.assertEqual(resp_batch_status['Id'],str(batch_status['_id']))
        self.assertEqual(resp_batch_status['stateHistory'][0]['state'],str(batch_status['state_history'][-1]['state']))


    def test_update_batch_status(self):
        entity_id = self.mock_data.inserted_batch_id
        workflow_id = self.mongodb_client['workflows'].find_one({'label':'Rejected'})['_id']
        update = {'entityId':str(entity_id),'workflowId':str(workflow_id)}
        path = test_const.BATCH_STATUS_PATHS['update_batch_status']
        resp = requests.put(url=test_const.HOST_SERVER+path,json=update,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        batch_status = self.mongodb_client[self.batch_status_collection].find_one({'batch_id':entity_id})
        self.assertEqual(batch_status['state_history'][0]['state'],workflow_id)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Batch Status API tests")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()