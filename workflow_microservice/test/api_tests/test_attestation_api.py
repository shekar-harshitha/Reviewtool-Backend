import unittest
import requests
import test.constants as test_const
from config import Config
from test.test_helper import (
    get_mongodb_client,
    get_auth, set_logger,
)
from test.setup_mock_data import (
    MockMetaData,
    setupMockData,
    tearDownMockData,
    resetMockData,
)
from bson import ObjectId
from parameterized import parameterized


class TestAttestationApi(unittest.TestCase):

    log = set_logger("Attestation API Tests")
    attestation_collection = test_const.COLLECTIONS['attestations']
    comments_collection = test_const.COLLECTIONS['comments']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up Attestation API test")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


    def test_get_attestation(self):
        """
        Arrange:
            getting mock attestation and setting up endpoint to get
        Act:
            calling get attestation endpoint
        Assert:
            checking some fields to feel we have gotten the right attestation from endpoint
        """
        attestation_id = self.mock_data.attestation_ids[0]
        attestation = self.mock_data.attestations[0]
        path = test_const.ATTESTATION_PATHS['get_attestation'].replace('<attestation_id>',str(attestation_id))
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        resp_attestation = resp.json()['attestation'][0]
        self.assertEqual(resp_attestation['phase'],attestation['phase'])
        self.assertEqual(resp_attestation['userId'],str(attestation['user_id']))


    @unittest.skip('NEED TO FIX')
    def test_get_attestation_by_entity(self):
        """
        Arrange:
            Get the expected attestation from DB and setup the attestation type and phase params for request
        Act:
            Request call to WMS
        Assert:
            Assert they are the same object via checking key attributes
        """
        req_params = {
            'attestationType':'final-review',
            'phase':'step-2'
        }
        entity_id = self.mock_data.attestation_mr_id
        attestation_fltr = {
            'entity_id':entity_id,
            'type':req_params['attestationType'],
            'phase':req_params['phase']
        }
        attestation = self.mongodb_client[self.attestation_collection].find_one(attestation_fltr)
        path = test_const.ATTESTATION_PATHS['get_attestation_by_entity'].replace('<entity_id>',str(entity_id))
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth,data=req_params)
        self.assertEqual(200,resp.status_code)
        resp_attestation = resp.json()['attestation'][0]
        self.assertEqual(resp_attestation['phase'], attestation['phase'])
        self.assertEqual(resp_attestation['userId'],str(attestation['user_id']))


    @parameterized.expand(
        [
            #Attestation Type, Phase, Entity Type
            ('visit-recognition-validation','step-1','medical_record'),
            ('visit-recognition-validation','step-2','encounter'),
            ('visit-recognition-validation','step-3','medical_record'),
            ('final-review','step-1','encounter'),
            ('final-review','step-2','medical_record'),
        ]
    )
    def test_post_attestation(self,attestation_type, phase, entity_type):
        """
        Arrange:

        Act:

        Assert:

        """
        if entity_type == 'medical_record':
            entity_id = str(self.mock_data.encounter_mr_id)
        else:
            entity_id = str(self.mock_data.encounter_ids[0])
        user_id = str(self.mock_data.qa_admin_user['_id'])
        new_attestation = {
            'userId': user_id,
            'entityId': entity_id,
            'attestationType':attestation_type,
            'phase':phase
        }
        path = test_const.ATTESTATION_PATHS['post_attestation']
        resp = requests.post(url=test_const.HOST_SERVER + path, json=new_attestation, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        attestation = self.mongodb_client[self.attestation_collection].find_one(
            {
                'user_id':ObjectId(user_id),
                'entity_id':ObjectId(entity_id),
                'type':attestation_type,
                'phase':phase
            })
        self.assertIsNotNone(attestation)


    def test_post_attestation_escalation(self,):
        """Test post attestation escalation

        validate that an attestation is created
        validate that a comment is created for MR
            if reason is other validate comment is attestation comment else should be attestation reason.
        """
        self.mock_data = resetMockData(self.mongodb_client)
        entity_id = str(self.mock_data.encounter_mr_id)
        user_id = str(self.mock_data.qa_admin_user['_id'])
        phase = 'step-test'
        new_attestation = {
            'userId': user_id,
            'entityId': entity_id,
            'phase': phase,
            'comment': 'just for test',
            'reason': 'mocking'
        }

        new_other_attestation = {
            **new_attestation,
            'reason': 'Other'
        }
        path = test_const.ATTESTATION_PATHS['post_attestation_escalation']

        # test for non other 'reason' edge case
        resp = requests.post(url=test_const.HOST_SERVER + path, json=new_attestation, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        attestation = self.mongodb_client[self.attestation_collection].find_one(
            {'user_id': ObjectId(user_id),
             'entity_id': ObjectId(entity_id),
             'phase': phase})
        self.assertIsNotNone(attestation)

        comment = self.mongodb_client[self.comments_collection].find_one(
            {'user_id': ObjectId(user_id),
             'medical_record_id': ObjectId(entity_id),
             'comment': new_attestation['reason']})

        self.assertIsNotNone(comment)

        # test for other 'reason' edge case comment should be the same as attestation comment.
        resp2 = requests.post(url=test_const.HOST_SERVER + path, json=new_other_attestation,
                             headers=self.user_auth)
        self.assertEqual(200, resp2.status_code)

        comment2 = self.mongodb_client[self.comments_collection].find_one(
            {'user_id': ObjectId(user_id),
             'medical_record_id': ObjectId(entity_id),
             'comment': new_attestation['comment']})

        self.assertIsNotNone(comment2)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Attestation API test")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()
