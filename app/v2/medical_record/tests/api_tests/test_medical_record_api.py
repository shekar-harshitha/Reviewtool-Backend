import unittest

from bson import ObjectId

from logger import BaseLogger
import requests
import tests.constants as test_const
import tests.test_data.test_data as test_data
from config import Config
from tests.test_helper import (
    get_mongodb_client,
    get_auth,
)
from tests.setup_mock_data import (
    setupMockData,
    tearDownMockData,
    MockMetaData, resetMockData,
)


class TestMedicalRecordApi(unittest.TestCase):
    log = BaseLogger("Medical Records API Tests")
    batch_collection = test_const.COLLECTIONS['batches']
    mr_collection = test_const.COLLECTIONS['medical_records']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()

    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication api tests")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],
                                 cls.mock_data.qa_admin_user['password'])

    def test_get_medical_records(self):
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_records']
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        # assert that we are getting all medical_records from mongodb
        self.assertEqual(self.mongodb_client[self.mr_collection].count(),
                         len(resp.json()['medicalRecords']))

    def test_get_medical_record(self):
        sample_mr = self.mongodb_client[self.mr_collection].find_one(
            {'medical_record_name': {'$regex': '^QA__'}})
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_record'].replace('<medical_record_id>',
                                                                             str(sample_mr['_id']))
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        mr_resp = resp.json()['medicalRecords'][0]
        self.assertEqual(sample_mr['medical_record_name'], mr_resp['medicalRecordName'])
        self.assertEqual(sample_mr['state_id'], mr_resp['stateId'])
        self.assertEqual(sample_mr['s3_url'], mr_resp['s3Url'])

    def test_create_medical_record_happy(self):
        insert_medical_record = test_data.sample_medical_record_insert
        insert_medical_record['batchId'] = str(self.mock_data.inserted_batch_id)
        path = test_const.MEDICAL_RECORD_PATHS['create_medical_record']
        resp = requests.post(url=test_const.HOST_SERVER + path, json=insert_medical_record,
                             headers=self.user_auth)
        self.assertEqual(200, resp.status_code)

    def test_create_medical_record_invalid_request_schema(self):
        insert_medical_record = test_data.sample_medical_record_insert
        insert_medical_record['batchId'] = str(self.mock_data.inserted_batch_id)
        insert_medical_record['invalidField'] = "tests"
        path = test_const.MEDICAL_RECORD_PATHS['create_medical_record']
        resp = requests.post(url=test_const.HOST_SERVER + path, json=insert_medical_record,
                             headers=self.user_auth)
        self.assertEqual(400, resp.status_code)

    def test_update_medical_record(self):
        update = {'comment': 'testing medical record update'}
        sample_mr = self.mongodb_client[self.mr_collection].find_one(
            {'medical_record_name': {'$regex': '^QA__'}})
        sample_mr_id = sample_mr['_id']
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_record'].replace('<medical_record_id>',
                                                                             str(sample_mr_id))
        resp = requests.put(url=test_const.HOST_SERVER + path, json=update, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        updated_sample_mr = self.mongodb_client[self.mr_collection].find_one({'_id': sample_mr_id})
        self.assertEqual(updated_sample_mr['comment'], update['comment'])

    def test_reinstate_medical_record_request_from_reject_report(self):
        """
        test v2.medical_record.controller.reinstate_medical_record_request

        validate a 200 response
        validate reject report is deleted
        validate status is `Waiting for VR Validation`
        """
        # stage reject report
        staged_reject_report = self.mock_data.inserted_reject_report
        medical_record_id = str(staged_reject_report['medical_record_id'])
        report_id = str(staged_reject_report['_id'])

        # get api path to test
        path = test_const.MEDICAL_RECORD_PATHS['reinstate_medical_record_request'].replace(
            '<medical_record_id>', str(medical_record_id))
        resp = requests.put(
            url=test_const.HOST_SERVER + path,
            headers=self.user_auth,
            json={
                'softReject': False
            },
        )

        # validate 200 response
        self.assertEqual(200, resp.status_code)

        # validate reject report validated is true in DB
        db_reject_report = self.mongodb_client[test_const.COLLECTIONS['reporting_reject']].find_one(
            {'_id': ObjectId(report_id)}
        )
        self.assertEqual(None, db_reject_report)

    @unittest.skip("Need to finish unittest")
    def test_get_medical_record_pdf(self):
        # TODO: want to supply our own medical record with valid pdf path
        mr_id = '602a962c46e681a1fce875f2'
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_record_pdf'].replace(
            '<medical_record_id>', mr_id)
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        pdf_url = resp.json()['url']
        pdf_resp = requests.get(pdf_url)
        # TODO: find out why not able to access medical record
        self.assertEqual(200, pdf_resp)

    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Medical Records API tests")
        # remove tests data
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()
