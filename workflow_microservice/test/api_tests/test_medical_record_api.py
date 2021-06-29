import unittest
from bson import ObjectId
import requests
import test.constants as test_const
import test.test_data as test_data
from config import Config
from test.test_helper import (
    get_mongodb_client,
    get_auth, set_logger,
)
from test.setup_mock_data import (
    setupMockData,
    tearDownMockData,
    MockMetaData,
)


class TestMedicalRecordApi(unittest.TestCase):

    log = set_logger("Medical Records API Tests")
    batch_collection = test_const.COLLECTIONS['batches']
    comments_collection = test_const.COLLECTIONS['comments']
    mr_collection = test_const.COLLECTIONS['medical_records']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication api tests")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


    def test_get_medical_records(self):
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_records']
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        # assert that we are getting all medical_records from mongodb
        number_medical_records_assigned_to_user = 0  # TODO: need to update
        self.assertEqual(number_medical_records_assigned_to_user,len(resp.json()['medicalRecords']))


    def test_get_medical_record(self):
        sample_mr = self.mongodb_client[self.mr_collection].find_one({'medical_record_name':{'$regex':'^iQuarticQuality'}})
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_record'].replace('<medical_record_id>',str(sample_mr['_id']))
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        mr_resp = resp.json()['medicalRecords'][0]
        self.assertEqual(sample_mr['medical_record_name'],mr_resp['medicalRecordName'])
        self.assertEqual(sample_mr['state_id'],mr_resp['stateId'])
        self.assertEqual(sample_mr['s3_url'],mr_resp['s3Url'])


    def test_create_medical_record_happy(self):
        insert_medical_record = test_data.sample_medical_record_insert
        insert_medical_record['batchId'] = str(self.mock_data.batch_id)
        path = test_const.MEDICAL_RECORD_PATHS['create_medical_record']
        resp = requests.post(url=test_const.HOST_SERVER + path, json=insert_medical_record, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)


    def test_create_medical_record_invalid_request_schema(self):
        insert_medical_record = test_data.sample_medical_record_insert
        insert_medical_record['batchId'] = str(self.mock_data.batch_id)
        insert_medical_record['invalidField'] = "tests"
        path = test_const.MEDICAL_RECORD_PATHS['create_medical_record']
        resp = requests.post(url=test_const.HOST_SERVER + path, json=insert_medical_record, headers=self.user_auth)
        self.assertEqual(400,resp.status_code)


    def test_update_medical_record(self):
        update = {'priority': 'very very high'}
        sample_mr = self.mongodb_client[
            self.mr_collection
        ].find_one({'medical_record_name': {'$regex': '^iQuarticQuality'}})
        sample_mr_id = sample_mr['_id']
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_record'].replace('<medical_record_id>',str(sample_mr_id))
        resp = requests.put(url=test_const.HOST_SERVER + path, json=update, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        updated_sample_mr = self.mongodb_client[self.mr_collection].find_one({'_id':sample_mr_id})
        self.assertEqual(updated_sample_mr['priority'],update['priority'])


    @unittest.skip('NEED TO FIX')
    def test_reinstate_medical_record_request_from_reject_report(self):
        """
        test app.medical_record.controller.reinstate_medical_record_request

        Validate a 200 response
        Validate reject report is deleted
        Validate status is `Waiting for VR Validation`
        Validate after api call an Attestation is created for
            medical record of type 'Reinstated Medical Record'.
        """
        # get user
        assignee = self.mock_data.qa_coder_user
        user_id = str(assignee['_id'])
        # stage reject report
        staged_reject_report = self.mock_data.reject_report
        medical_record_id = str(staged_reject_report['medical_record_id'])
        report_id = str(staged_reject_report['_id'])
        comment = 'Hello World'

        # get api path to test
        path = test_const.MEDICAL_RECORD_PATHS['reinstate_medical_record_request'].replace(
            '<medical_record_id>', str(medical_record_id))
        resp = requests.put(
            url=test_const.HOST_SERVER + path,
            headers=self.user_auth,
            json={
                'assignedToId': user_id,
                'softReject': False,
                'comment': comment,
            },
        )

        # validate 200 response
        self.assertEqual(200, resp.status_code)

        # validate reject report has been removed from the DB
        db_reject_report = self.mongodb_client[test_const.COLLECTIONS['reporting_reject']].find_one(
            {'_id': ObjectId(report_id)}
        )
        self.assertEqual(None, db_reject_report)

        # validate Reinstated attestation was created
        attestation_entity = self.mongodb_client[test_const.COLLECTIONS['attestations']].find_one(
            {
                'entity_id': ObjectId(medical_record_id),
                'type': 'Reinstate'
            }
        )

        self.assertIsNotNone(attestation_entity)

        # validate Reinstated comment was added
        comment_entry = self.mongodb_client[self.comments_collection].find_one(
            {'user_id': ObjectId(self.mock_data.qa_admin_user["_id"]),
             'medical_record_id': ObjectId(medical_record_id),
             'comment': comment})

        self.assertIsNotNone(comment_entry)


    @unittest.skip("Need to finish unittest")
    def test_get_medical_record_pdf(self):
        # TODO: (US 25867) want to supply our own medical record with valid pdf path
        mr_id = '602a962c46e681a1fce875f2'
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_record_pdf'].replace('<medical_record_id>',mr_id)
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        pdf_url = resp.json()['url']
        pdf_resp = requests.get(pdf_url)
        # TODO: (US 25867) find out why not able to access medical record
        self.assertEqual(200,pdf_resp)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Medical Records API tests")
        # remove tests data
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()