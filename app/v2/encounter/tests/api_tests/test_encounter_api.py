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
    resetMockData
)
from parameterized import parameterized
from bson import ObjectId


class TestEncounterApi(unittest.TestCase):

    log = BaseLogger("Encounter API Tests")
    batch_collection = test_const.COLLECTIONS['batches']
    mr_collection = test_const.COLLECTIONS['medical_records']
    ocr_collection = test_const.COLLECTIONS['ocr']
    encounter_collection = test_const.COLLECTIONS['encounters']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up encounter api tests")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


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
        self.assertEqual(actual_encounter['vrDetails']['medicalRecordId'], str(self.mock_data.inserted_encounter_mr_id))


    def test_get_encounters_by_medical_id(self):
        medical_record_id = self.mock_data.inserted_encounter_mr_id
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
        encounter_insert['medicalRecordId'] = str(self.mock_data.inserted_encounter_mr_id)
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
        # NOTE: seems to work for vr_labels but not icd_labels
        expected_is_valid_value = 'no'
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        initial_encounter = self.mongodb_client['encounters'].find_one({'_id': encounter_id})
        encounter_vr_label_id = str(initial_encounter['vr_recognition_labels'][0]['label_id'])
        path = test_const.ENCOUNTER_PATHS['is_encounter_valid'].replace('<encounter_id>',str(encounter_id))
        resp = requests.put(url=test_const.HOST_SERVER+path,
            json={'isValid':expected_is_valid_value,'labelId':encounter_vr_label_id},
            headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        updated_encounter = self.mongodb_client['encounters'].find_one({'_id':encounter_id})
        self.assertEqual(expected_is_valid_value,updated_encounter['vr_recognition_labels'][0]['is_valid'])


    @parameterized.expand(test_data.sample_encounter_labels_inserts)
    def test_add_vr_label_to_encounter(self, service, labels):
        labels = {'service':service,'labels':labels}
        icd_insert = (labels['service'] == 'ICD')
        encounter_attr = 'icd_recognition_labels' if icd_insert else 'vr_recognition_labels'
        if icd_insert:
            label_id = str(self.mongodb_client['commercialModelMapping'].find_one({'description':'Salmonella meningitis'})['_id'])
        else:
            label_id = str(self.mongodb_client['labels'].find_one({'label':'Patient_Name_Identifier'})['_id'])
        labels['labels'][0]['labelId'] = label_id
        labels['labels'][0]['locations'][0]['pageId'] = str(self.mock_data.inserted_encounter_end_page_locations_ids[0])
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        path = test_const.ENCOUNTER_PATHS['put_labels_on_encounter'].replace('<encounter_id>', str(encounter_id))
        resp = requests.put(url=test_const.HOST_SERVER + path,json=labels,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        encounter_value = self.mongodb_client[self.encounter_collection].find_one({'_id':encounter_id})
        # validate new label
        self.assertEqual(str(encounter_value[encounter_attr][-1]['label_id']),str(label_id))
        self.assertEqual(str(encounter_value[encounter_attr][-1]['locations'][0]['page_id']),
                         str(self.mock_data.inserted_encounter_end_page_locations_ids[0]))


    def test_can_delete_icd_label_on_encounter(self):
        self.mock_data = resetMockData(self.mongodb_client)
        user_id = self.mock_data.qa_admin_user['_id']
        req_body = {
            'userId': str(user_id),
            'reason':'no reason just testing',
            'comment':'no comment just testing'
        }
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        encounter = self.mongodb_client['encounters'].find_one({'_id':encounter_id})
        label_id = encounter['icd_recognition_labels'][0]['label_id']
        path = test_const.ENCOUNTER_PATHS['delete_icd_label_on_encounter']\
            .replace('<encounter_id>', str(encounter_id))\
            .replace('<label_id>', str(label_id))
        resp = requests.delete(url=test_const.HOST_SERVER + path, json=req_body, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        deleted_encounter = self.mongodb_client['encounters'].find_one({'_id':encounter_id})
        self.assertTrue(deleted_encounter['icd_recognition_labels'][0]['deleted'])


    def test_can_delete_location_label_on_encounter(self):
        self.mock_data = resetMockData(self.mongodb_client)
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        encounter = self.mongodb_client['encounters'].find_one({'_id':encounter_id})
        locationr = encounter['icd_recognition_labels'][0]['locations'][0]
        location = {
            'pageId':str(locationr['page_id']),
            'startIdx':locationr['start_idx'],
            'endIdx':locationr['end_idx'],
            'value':locationr['value'],
            'deleted':locationr['deleted']
        }
        req_body = {'location':location}
        label_id = encounter['icd_recognition_labels'][0]['label_id']
        path = test_const.ENCOUNTER_PATHS['delete_icd_label_on_encounter']\
            .replace('<encounter_id>', str(encounter_id))\
            .replace('<label_id>', str(label_id))
        resp = requests.delete(url=test_const.HOST_SERVER + path, json=req_body, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        deleted_encounter = self.mongodb_client['encounters'].find_one({'_id':encounter_id})
        self.assertTrue(deleted_encounter['icd_recognition_labels'][0]['locations'][0]['deleted'])


    def test_update_icd_label_on_encounter(self):
        self.mock_data = resetMockData(self.mongodb_client)
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        encounter = self.mongodb_client['encounters'].find_one({'_id': encounter_id})
        icd_label = encounter['icd_recognition_labels'][0]
        new_label = test_data.sample_encounter_label_insert
        new_label['labelId'] = str(icd_label['label_id'])
        new_label['locations'][0]['pageId'] = str(icd_label['locations'][0]['page_id'])
        user_id = self.mock_data.qa_admin_user['_id']
        req_body = {'userId':str(user_id),'label': new_label}
        label_id = icd_label['label_id']
        path = test_const.ENCOUNTER_PATHS['put_icd_label_on_encounter'] \
            .replace('<encounter_id>', str(encounter_id)) \
            .replace('<label_id>', str(label_id))
        resp = requests.put(url=test_const.HOST_SERVER + path, json=req_body, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        updated_encounter = self.mongodb_client['encounters'].find_one({'_id':encounter_id})
        # assert there is a new icd label with this new label id
        self.assertEqual(str(updated_encounter['icd_recognition_labels'][-1]['label_id']),new_label['labelId'])
        # assert the previous icd with this recognition label is marked as deleted
        self.assertTrue(updated_encounter['icd_recognition_labels'][0]['deleted'])
        # assert there is a new attestation with this label id
        self.assertGreaterEqual(1,self.mongodb_client['attestations'].count(
            {'user_id':user_id, 'entity_id':encounter_id,'labels.label_id':new_label['labelId']}))


    def test_post_icd_label_on_encounter(self):
        self.mock_data = resetMockData(self.mongodb_client)
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        encounter = self.mongodb_client['encounters'].find_one({'_id': encounter_id})
        icd_label = encounter['icd_recognition_labels'][0]
        new_label = test_data.sample_encounter_label_insert
        new_label['labelId'] = str(icd_label['label_id'])
        new_label['locations'][0]['pageId'] = str(icd_label['locations'][0]['page_id'])
        user_id = self.mock_data.qa_admin_user['_id']
        req_body = {'userId':str(user_id),'label': new_label}
        path = test_const.ENCOUNTER_PATHS['post_icd_label_on_encounter'] \
            .replace('<encounter_id>', str(encounter_id))
        resp = requests.post(url=test_const.HOST_SERVER + path, json=req_body, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        updated_encounter = self.mongodb_client['encounters'].find_one({'_id':encounter_id})
        # assert there is a new icd label with this new label id
        self.assertEqual(str(updated_encounter['icd_recognition_labels'][-1]['label_id']),new_label['labelId'])
        # assert there is a new attestation with this label id
        self.assertGreaterEqual(1,self.mongodb_client['attestations'].count(
            {'user_id':user_id, 'entity_id':encounter_id,'labels.label_id':new_label['labelId']}))


    def test_get_icd_label_on_encounter(self):
        self.mock_data = resetMockData(self.mongodb_client)
        encounter_id = self.mock_data.inserted_encounter_ids[0]
        encounter = self.mongodb_client['encounters'].find_one({'_id': encounter_id})
        vr_label = encounter['vr_recognition_labels'][0]
        label_id = vr_label['label_id']
        path = test_const.ENCOUNTER_PATHS['get_label_on_encounter'] \
            .replace('<encounter_id>', str(encounter_id)) \
            .replace('<label_id>', str(label_id))
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        resp_label = resp.json()['label']
        self.assertEqual(200, resp.status_code)
        self.assertEqual(str(vr_label['label_id']),resp_label['labelId'])
        self.assertEqual(str(vr_label['locations'][0]['page_id']),resp_label['locations'][0]['pageId'])


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Encounter API tests")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()