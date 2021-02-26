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
    setupMockData,
    tearDownMockData,
    MockMetaData
)


class TestOCRApi(unittest.TestCase):

    log = BaseLogger("OCR API Tests")
    batch_collection = test_const.COLLECTIONS['batches']
    mr_collection = test_const.COLLECTIONS['medical_records']
    ocr_collection = test_const.COLLECTIONS['ocr']
    encounter_collection = test_const.COLLECTIONS['encounters']
    sut_config = Config()
    user_auth = get_auth(qa_admin_user['username'],qa_admin_user['password'])
    mongodb_client = get_mongodb_client()
    insert_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication api tests")
        # insert tests data
        cls.insert_data = setupMockData(cls.mongodb_client)


    def test_get_ocrs(self):
        expected_ocr = self.mongodb_client[self.ocr_collection].find_one({'_id':self.insert_data.inserted_ocr_ids[0]})
        path = test_const.OCR_PATHS['get_ocr'].replace('<ocr_page_id>',str(expected_ocr['_id']))
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        # assert that we are getting all medical_records from mongodb
        # TODO: may want to suggest returning one rather than a list of one
        actual_ocr = resp.json()['pages'][0]
        self.assertEqual(expected_ocr['content'],actual_ocr['content'])
        self.assertEqual(expected_ocr['page_number'],actual_ocr['pageNumber'])


    def test_get_ocrs_by_medical_record_id(self):
        expected_ocrs = self.mongodb_client[self.ocr_collection].find({'medical_record_id': self.insert_data.ocrs_mr_id})
        path = test_const.OCR_PATHS['get_ocr_by_medical_record_id'].replace('<medical_record_id>', str(self.insert_data.ocrs_mr_id))
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        actual_ocrs = resp.json()['pages']
        # assert list of ids is equal
        actual_ocr_ids = [str(e['_id']) for e in expected_ocrs]
        actual_ocr_ids.sort()
        expected_ocr_ids = [a['Id'] for a in actual_ocrs]
        expected_ocr_ids.sort()
        self.assertListEqual(actual_ocr_ids, expected_ocr_ids)


    def test_create_ocr_happy(self):
        created_ocr = test_data.sample_ocr_insert
        created_ocr['medicalRecordId'] = str(self.insert_data.ocrs_mr_id)
        path = test_const.OCR_PATHS['create_ocr']
        resp = requests.post(url=test_const.HOST_SERVER + path, json=created_ocr, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        saved_ocr = self.mongodb_client[self.ocr_collection].find_one({'content':created_ocr['content']})
        self.assertEqual(created_ocr['medicalRecordId'],str(saved_ocr['medical_record_id']))
        self.assertEqual(created_ocr['pageNumber'],saved_ocr['page_number'])


    def test_create_ocr_invalid_request_parameters(self):
        created_ocr = test_data.sample_ocr_insert
        created_ocr['invalid_param'] = 'tests'
        path = test_const.OCR_PATHS['create_ocr']
        resp = requests.post(url=test_const.HOST_SERVER + path, json=created_ocr, headers=self.user_auth)
        self.assertEqual(400,resp.status_code)


    def test_get_ocrs_by_encounter_id(self):
        # note need to have ocr's for each consecutive page from start page to end page
        # with encounter's medical record id in order to not fail endpoint
        encounter_id = self.insert_data.inserted_encounter_ids[0]
        encounter = self.mongodb_client[self.encounter_collection].find_one({'_id': encounter_id})
        # hard coded at this time to pages between 1 and 5
        expected_ocrs = self.mongodb_client[self.ocr_collection].find({"$and": [
            {'medical_record_id':encounter['medical_record_id']},{'page_number':{'$lte':5,'$gte':1}}]})
        path = test_const.OCR_PATHS['get_ocr_by_encounter_id'].replace('<encounter_id>', str(encounter_id))
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        actual_ocr_ids = [e['Id'] for e in resp.json()['pages']]
        actual_ocr_ids.sort()
        expected_ocr_ids = [str(e['_id']) for e in expected_ocrs]
        expected_ocr_ids.sort()
        self.assertListEqual(actual_ocr_ids,expected_ocr_ids)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down OCR API tests")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()