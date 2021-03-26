import unittest
from logger import BaseLogger
import requests
import test.constants as test_const
from config import Config
from test.setup_mock_data import (
    setupMockData,
    tearDownMockData,
    MockMetaData,
)
from parameterized import parameterized
from test.test_helper import (get_auth, get_mongodb_client)

class TestEncounterStatusApi(unittest.TestCase):

    log = BaseLogger("Encounter Status API Tests")
    encounter_status_collection = test_const.COLLECTIONS['encounter_status']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up Encounter Status API test")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


    def test_get_encounter_status(self):
        encounter_id = self.mock_data.encounter_ids[0]
        path = test_const.ENCOUNTER_STATUS_PATHS['get_encounter_status'].replace('<encounter_id>', str(encounter_id))
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        resp_encounter_status = resp.json()['encounterStatus']
        encounter_status = self.mongodb_client[self.encounter_status_collection].find_one({'encounter_id': encounter_id})
        self.assertEqual(resp_encounter_status['Id'], str(encounter_status['_id']))


    @parameterized.expand([
        ('In Progress'),
        ('Deleted'),
        ('Complete'),
    ])
    def test_update_encounter_status(self, label):
        entity_id = self.mock_data.encounter_ids[0]
        workflow_id = self.mongodb_client['workflows'].find_one({'label': label})['_id']
        update = {'entityId': str(entity_id), 'workflowId': str(workflow_id), 'service': 'vr'}
        path = test_const.ENCOUNTER_STATUS_PATHS['update_encounter_status']
        resp = requests.put(url=test_const.HOST_SERVER+path, json=update, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        encounter_status = self.mongodb_client[self.encounter_status_collection].find_one({'encounter_id': entity_id})
        self.assertEqual(str(encounter_status['state_history'][-1]['state']), str(workflow_id))


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Encounter Status API test")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()