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
from bson.json_util import dumps

class TestEncounterApi(unittest.TestCase):

    log = BaseLogger("Encounter API Tests")
    batch_collection = test_const.COLLECTIONS['batches']
    mr_collection = test_const.COLLECTIONS['medical_records']
    ocr_collection = test_const.COLLECTIONS['ocr']
    encounter_collection = test_const.COLLECTIONS['encounters']
    sut_config = Config()
    user_auth = get_auth(qa_admin_user['username'],qa_admin_user['password'])
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication api tests")
        # insert mock data
        cls.mock_data = setupMockData(cls.mongodb_client)


    def test_get_encounter(self):
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        expected_encounter = self.mongodb_client[self.encounter_collection].find_one({'_id':encounter_id})
        path = test_const.ENCOUNTER_PATHS['get_encounter'].replace('<encounter_id>',str(encounter_id))
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        actual_encounter = resp.json()
        # assertions
        self.assertEqual(actual_encounter['Id'],str(expected_encounter['_id']))
        self.assertEqual(actual_encounter['confidenceScore'],expected_encounter['confidence_score'])
        self.assertEqual(actual_encounter['isValid'],expected_encounter['is_valid'])
        self.assertEqual(actual_encounter['medicalRecordId'],str(expected_encounter['medical_record_id']))
        self.assertEqual(actual_encounter['vrDetails']['medicalRecordId'],str(self.mock_data.encounter_mr_id))


    def test_get_encounters_by_medical_id(self):
        medical_record_id = self.mock_data.encounter_mr_id
        expected_encounters = self.mongodb_client[self.encounter_collection].find({'medical_record_id':medical_record_id})
        path = test_const.ENCOUNTER_PATHS['get_encounters_by_medical_record'].replace('<medical_record_id>', str(medical_record_id))
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        actual_encounters = resp.json()['encounters']
        actual_encounter_ids = [e['Id'] for e in actual_encounters]
        actual_encounter_ids.sort()
        expected_encounter_ids = [str(e['_id']) for e in expected_encounters]
        expected_encounter_ids.sort()
        self.assertListEqual(actual_encounter_ids,expected_encounter_ids)


    def test_create_encounter_happy(self):
        encounter_insert = test_data.sample_encounter_insert
        encounter_insert['medicalRecordId'] = str(self.mock_data.encounter_mr_id)
        # encounter start
        encounter_insert['vrRecognitionLabels'][0]['labelId'] = \
            str(self.mongodb_client['labels'].find_one({'label': 'Encounter_Start'})['_id'])
        encounter_insert['vrRecognitionLabels'][0]['locations'][0]['pageId'] = str(self.mock_data.inserted_ocr_ids[0])
        # encounter end
        encounter_insert['vrRecognitionLabels'][1]['labelId'] = \
            str(self.mongodb_client['labels'].find_one({'label':'Encounter_End'})['_id'])
        encounter_insert['vrRecognitionLabels'][1]['locations'][0]['pageId'] = str(self.mock_data.inserted_ocr_ids[1])
        path = test_const.ENCOUNTER_PATHS['create_encounter']
        resp = requests.post(url=test_const.HOST_SERVER + path, json=encounter_insert, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)


    def test_is_encounter_valid_update(self):
        expected_is_valid_value = 'no'
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        path = test_const.ENCOUNTER_PATHS['is_encounter_valid'].replace('<encounter_id>',str(encounter_id))
        resp = requests.put(url=test_const.HOST_SERVER+path,
            json={'isValid':expected_is_valid_value,'labelId':str(self.mock_data.inserted_label_ids[0])},
            headers=self.user_auth)
        self.assertEqual(200,resp.status_code)


    def test_add_vr_label_to_encounter(self):
        patientNameId = '60283a01e62e71c3799343f1'
        labels = {
            'service':'VR',
            'labels':[
                {
                    'labelId':f'{patientNameId}',
                    'locations':[
                        {
                            'pageId': str(self.mock_data.encounter_end_page_locations_ids[0]),
                            'startIdx': '3',
                            'endIdx': '4',
                            'value': '',
                            'deleted': False
                        }
                    ],
                    'isValid':'yes',
                    'deleted':False
                }
            ]
        }
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        path = test_const.ENCOUNTER_PATHS['put_labels_on_encounter'].replace('<encounter_id>', str(encounter_id))
        resp = requests.put(url=test_const.HOST_SERVER + path,json=labels,headers=self.user_auth)
        encounter_value = self.mongodb_client[self.encounter_collection].find_one({'_id':encounter_id})
        # validate new label
        self.assertEqual(str(encounter_value['vr_recognition_labels'][0]['label_id']),patientNameId)
        self.assertEqual(str(encounter_value['vr_recognition_labels'][0]['locations'][0]['page_id']),
            str(self.mock_data.encounter_end_page_locations_ids[0]))



    def test_add_icd_label_to_encounter(self):
        salmonellaSepsis = '60283a0f279d726ca26b5413'
        labels = {
            'service':'ICD',
            'labels':[
                {
                    'labelId':f'{salmonellaSepsis}',
                    'locations':[
                        {
                            'pageId': str(self.mock_data.encounter_end_page_locations_ids[0]),
                            'startIdx': '3',
                            'endIdx': '4',
                            'value': '',
                            'deleted': False
                        }
                    ],
                    'isValid':'yes',
                    'deleted':False
                }
            ]
        }
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        path = test_const.ENCOUNTER_PATHS['put_labels_on_encounter'].replace('<encounter_id>', str(encounter_id))
        resp = requests.put(url=test_const.HOST_SERVER + path,json=labels,headers=self.user_auth)
        encounter_value = self.mongodb_client[self.encounter_collection].find_one({'_id':encounter_id})
        # validate new label
        self.assertEqual(str(encounter_value['icd_recognition_labels'][0]['label_id']),salmonellaSepsis)
        self.assertEqual(str(encounter_value['icd_recognition_labels'][0]['locations'][0]['page_id']),
            str(self.mock_data.encounter_end_page_locations_ids[0]))



    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Encounter API tests")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()