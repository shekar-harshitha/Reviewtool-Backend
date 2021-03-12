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
from bson import ObjectId
from parameterized import parameterized


class TestMedicalRecordStatusApi(unittest.TestCase):

    log = BaseLogger("Medical Record Status API Tests")
    medical_record_collection = test_const.COLLECTIONS['medical_records']
    medical_record_status_collection = test_const.COLLECTIONS['medical_record_status']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up Medical Record Status API tests")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


    @parameterized.expand([
        ('Rejected',False),
        ('Complete',True),
        ('Soft Reject',False),
        ('VR Validation Complete',True),
    ])
    def test_update_medical_record_status(self, workflow_status, assignee_removed):
        entity_id = self.mock_data.inserted_mr_ids[0]
        workflow_id = self.mongodb_client['workflows'].find_one({'label':workflow_status})['_id']
        user_id = self.mock_data.qa_admin_user['_id']
        update = {'entityId':str(entity_id),'userId':str(user_id),'reason':'no reason...just testing'}
        path = test_const.MEDICAL_RECORD_STATUS_PATHS['update_medical_record_status']\
            .replace('<workflow_status_id>',str(workflow_id))
        resp = requests.put(url=test_const.HOST_SERVER+path,json=update,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        mr = self.mongodb_client[self.medical_record_collection].find_one({'_id':entity_id})
        mr_status = self.mongodb_client[self.medical_record_status_collection].find_one({'medical_record_id':entity_id})
        self.assertEqual(str(workflow_id),str(mr['state_id']))
        self.assertEqual(str(workflow_id),str(mr_status['state_history'][0]['state']))
        if(assignee_removed):
            self.assertIsNone(mr['assigned_id'])
        else:
            self.assertEqual(str(mr['assigned_id']),str(user_id))


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Medical Record Status API tests")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()