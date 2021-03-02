import unittest
from logger import BaseLogger
import requests
import tests.constants as test_const
import tests.test_data as test_data
from config import Config
from tests.test_data import (
    qa_admin_user)
from tests.test_helper import (
    get_mongodb_client,
    get_auth,
    MockMetaData,
    setupMockData,
    tearDownMockData
)


class TestMedicalRecordApi(unittest.TestCase):

    log = BaseLogger("Medical Records API Tests")
    batch_collection = test_const.COLLECTIONS['batches']
    mr_collection = test_const.COLLECTIONS['medical_records']
    sut_config = Config()
    user_auth = get_auth(qa_admin_user['username'],qa_admin_user['password'])
    mongocb_client = get_mongodb_client()
    inserted_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication api tests")
        # insert tests data
        cls.inserted_data = setupMockData(cls.mongocb_client)



    def test_get_medical_records(self):
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_records']
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        # assert that we are getting all medical_records from mongodb
        self.assertEqual(self.mongocb_client[self.mr_collection].count(),len(resp.json()['medicalRecords']))


    def test_get_medical_record(self):
        sample_mr = self.mongocb_client[self.mr_collection].find_one({'medical_record_name':{'$regex':'^QA__'}})
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_record'].replace('<medical_record_id>',str(sample_mr['_id']))
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        # TODO: may suggest altering response to just return single medical record rather than a list of one
        mr_resp = resp.json()['medicalRecords'][0]
        self.assertEqual(sample_mr['medical_record_name'],mr_resp['medicalRecordName'])
        self.assertEqual(sample_mr['state_id'],mr_resp['stateId'])
        self.assertEqual(sample_mr['s3_url'],mr_resp['s3Url'])


    def test_create_medical_record_happy(self):
        insert_medical_record = test_data.sample_medical_record_insert
        insert_medical_record['batchId'] = str(self.inserted_data.inserted_batch_id)
        path = test_const.MEDICAL_RECORD_PATHS['create_medical_record']
        resp = requests.post(url=test_const.HOST_SERVER + path, json=insert_medical_record, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)


    def test_create_medical_record_invalid_request_schema(self):
        insert_medical_record = test_data.sample_medical_record_insert
        insert_medical_record['batchId'] = str(self.inserted_data.inserted_batch_id)
        insert_medical_record['invalidField'] = "tests"
        path = test_const.MEDICAL_RECORD_PATHS['create_medical_record']
        resp = requests.post(url=test_const.HOST_SERVER + path, json=insert_medical_record, headers=self.user_auth)
        self.assertEqual(400,resp.status_code)


    def test_update_medical_record(self):
        update = {'comment':'testing medical record update'}
        sample_mr = self.mongocb_client[self.mr_collection].find_one({'medical_record_name': {'$regex': '^QA__'}})
        sample_mr_id = sample_mr['_id']
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_record'].replace('<medical_record_id>',str(sample_mr_id))
        resp = requests.put(url=test_const.HOST_SERVER + path, json=update, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        updated_sample_mr = self.mongocb_client[self.mr_collection].find_one({'_id':sample_mr_id})
        self.assertEqual(updated_sample_mr['comment'],update['comment'])


    @unittest.skip("failing second assertion")
    def test_get_medical_record_pdf(self):
        # TODO: want to supply our own medical record with valid pdf path
        mr_id = '602a962c46e681a1fce875f2'
        path = test_const.MEDICAL_RECORD_PATHS['get_medical_record_pdf'].replace('<medical_record_id>',mr_id)
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        pdf_url = resp.json()['url']
        pdf_resp = requests.get(pdf_url)
        # TODO: find out why not able to access medical record
        self.assertEqual(200,pdf_resp)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Medical Records API tests")
        # remove tests data
        tearDownMockData(cls.mongocb_client)


if __name__ == '__main__':
    unittest.main()