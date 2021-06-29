import unittest
from dataclasses import asdict
from bson import ObjectId
import requests
import test.constants as test_const
from app.label_position import constants as mut_const
from config import Config
from test.test_helper import (
    get_mongodb_client,
    get_auth, set_logger
)
from test.setup_mock_data import (
    MockMetaData,
    setupMockData,
    tearDownMockData
)
from bson.json_util import dumps

from app.label_position.models import generate_label_position_dao
from app.label_position.service import generate_label_position


class TestLabelPositionApi(unittest.TestCase):
    log = set_logger("Label Position API Tests")
    batch_status_collection = test_const.COLLECTIONS['label_position']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()
    inserted_label_positions = []

    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up Label Position API test")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'], cls.mock_data.qa_admin_user['password'])
        cls.generate_label_position = lambda l: generate_label_position_dao(
            medical_record_id=ObjectId(),
            encounter_id=ObjectId(),
            label_id=ObjectId(),
            service=mut_const.ICD_SERVICE,
            is_valid=mut_const.VALID,
            deleted=False,
            boundary=None,
            locations=[
                {
                    'page_id': ObjectId(),
                    'start_idx': 1,
                    'end_idx': 9,
                    'value': 'position location 1',
                    'deleted': True,
                },
                {
                    'page_id': ObjectId(),
                    'start_idx': 1,
                    'end_idx': 9,
                    'value': 'position location 2',
                    'deleted': False,
                },
                {
                    'page_id': ObjectId(),
                    'start_idx': 1,
                    'end_idx': 9,
                    'value': 'position location 3',
                    'deleted': True,
                },
                {
                    'page_id': ObjectId(),
                    'start_idx': 1,
                    'end_idx': 9,
                    'value': 'position location 4',
                    'deleted': False,
                },

            ]
        )

    def test_get_encounter_labels(self):
        self.test_cleanup()
        # returns batch with latest state history
        # we expect latest state history to be last item in list
        params = [
            ({}, {}, 4),
            (
                {'includeLabelName': True},
                {'labelName': ['TestingLabel_1', 'TestingLabel_2', 'A021', 'Encounter_Start', 'Encounter_End']},
                4
            ),
        ]
        for req, expected_attributes, expected_count in params:
            with self.subTest(req=req, expected_attributes=expected_attributes, expected_count=expected_count):
                encounter_id = self.mock_data.encounter_ids[0]
                path = test_const.LABEL_POSITION_PATHS['get_encounter_labels'].replace('<encounter_id>',
                                                                                       str(encounter_id))
                resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth, data=req)
                self.assertEqual(200, resp.status_code)
                label_positions = resp.json()['labelPositions']
                self.assertEqual(expected_count, len(label_positions))
                for k, v in expected_attributes.items():
                    for label_position in label_positions:
                        if type(v) == list:
                            self.assertTrue(label_position[k] in v)
                        else:
                            self.assertEqual(label_position[k], v)

    def test_get_medical_record_labels(self):
        self.test_cleanup()
        # returns batch with latest state history
        # we expect latest state history to be last item in list
        params = [
            ({}, {}, 8),
            (
                {'includeLabelName': True},
                {'labelName': ['TestingLabel_1', 'TestingLabel_2', 'A021', 'Encounter_Start', 'Encounter_End']},
                8
            ),
        ]
        for req, expected_attributes, expected_count in params:
            with self.subTest(req=req, expected_attributes=expected_attributes, expected_count=expected_count):
                mr_id = self.mock_data.mr_ids[0]
                path = test_const.LABEL_POSITION_PATHS['get_medical_record_labels'].replace('<medical_record_id>',
                                                                                            str(mr_id))
                resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth, data=req)
                self.assertEqual(200, resp.status_code)
                # print(resp.json())
                label_positions = resp.json()['labelPositions']
                self.assertEqual(expected_count, len(label_positions))
                for k, v in expected_attributes.items():
                    for label_position in label_positions:
                        if type(v) == list:
                            self.assertTrue(label_position[k] in v)
                        else:
                            self.assertEqual(label_position[k], v)

    def test_get_encounter_annotations(self):
        self.test_cleanup()
        # returns batch with latest state history
        # we expect latest state history to be last item in list
        params = [
            ({}, [self.mock_data.ocr_ids[0], self.mock_data.ocr_ids[1]]),
            ({'service': 'icd'}, [self.mock_data.ocr_ids[0]]),
        ]
        for req, expected_unique_page_count in params:
            with self.subTest(req=req, expected_unique_page_count=expected_unique_page_count):
                encounter_id = self.mock_data.encounter_ids[0]
                path = test_const.LABEL_POSITION_PATHS['get_encounter_annotations'].replace('<encounter_id>',
                                                                                            str(encounter_id))
                resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth, data=req)
                self.assertEqual(200, resp.status_code)
                # print(resp.json())
                annotations = resp.json()['annotations']
                actual_keys = list(annotations.keys())
                actual_keys.sort()
                expected_keys = [str(e) for e in expected_unique_page_count]
                expected_keys.sort()
                self.assertEqual(expected_keys, actual_keys)

    def test_get_medical_record_annotations(self):
        self.test_cleanup()
        # returns batch with latest state history
        # we expect latest state history to be last item in list
        params = [
            ({}, [self.mock_data.ocr_ids[0], self.mock_data.ocr_ids[1]]),
            ({'service': 'icd'}, [self.mock_data.ocr_ids[0]]),
            ({'boundariesOnly': True}, [self.mock_data.ocr_ids[0]]),
        ]
        for req, expected_unique_page_count in params:
            with self.subTest(req=req, expected_unique_page_count=expected_unique_page_count):
                mr_id = self.mock_data.mr_ids[0]
                path = test_const.LABEL_POSITION_PATHS['get_medical_record_annotations'].replace('<medical_record_id>',
                                                                                                 str(mr_id))
                resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth, data=req)
                self.assertEqual(200, resp.status_code)
                # print(resp.json())
                annotations = resp.json()['annotations']
                actual_keys = list(annotations.keys())
                actual_keys.sort()
                expected_keys = [str(e) for e in expected_unique_page_count]
                expected_keys.sort()
                self.assertEqual(actual_keys, expected_keys)

    def test_view_next_label_location(self):
        """
        Arrange: setup params for sub tests
        Act: call API endpoint
        Assert: assert label in DB is as expected
        """
        sample_label_position = self.generate_label_position()
        inserted_id = self.mongodb_client[test_const.COLLECTIONS['label_position']].insert_one(
            asdict(sample_label_position)).inserted_id
        self.inserted_label_positions.append(inserted_id)
        params = [
            ('position location 4', True),
            ('NOT FOUND', False),
            ('NOT FOUND', False),
        ]
        for expected_top_location_val, valid_label in params:
            with self.subTest():
                path = test_const.LABEL_POSITION_PATHS['view_next_label_location'] \
                    .replace('<encounter_id>', str(sample_label_position.encounter_id)) \
                    .replace('<label_id>', str(sample_label_position.label_id))
                resp = requests.put(url=test_const.HOST_SERVER + path, headers=self.user_auth)
                self.assertEqual(200, resp.status_code)
                valid_label_resp = resp.json()['validLabel']
                self.assertEqual(valid_label, valid_label_resp)
                updated_sample_lp = self.mongodb_client[test_const.COLLECTIONS['label_position']].find_one(
                    {'_id': inserted_id})
                actual_top_location_val = next(
                    (ll['value'] for ll in updated_sample_lp['locations'] if ll['deleted'] is False),
                    'NOT FOUND'
                )
                self.assertEqual(expected_top_location_val, actual_top_location_val)

    def test_delete_all_label_location(self):
        """
        Arrange: setup params for sub tests
        Act: call API endpoint
        Assert: assert label in DB is as expected
        """
        sample_label_position = self.generate_label_position()
        sample_label_position.encounter_id = self.mock_data.encounter_ids[0]
        inserted_id = self.mongodb_client[test_const.COLLECTIONS['label_position']].insert_one(
            asdict(sample_label_position)).inserted_id
        self.inserted_label_positions.append(inserted_id)
        path = test_const.LABEL_POSITION_PATHS['delete_all_label_locations'] \
            .replace('<encounter_id>', str(sample_label_position.encounter_id)) \
            .replace('<label_id>', str(sample_label_position.label_id))
        data = {
            'userId': str(self.mock_data.qa_admin_user['_id']),
            'reason': 'deleting lp reason',
            'comment': 'deleting lp comment',
        }
        resp = requests.put(url=test_const.HOST_SERVER + path, headers=self.user_auth, json=data)
        self.assertEqual(200, resp.status_code)
        updated_sample_lp = self.mongodb_client[test_const.COLLECTIONS['label_position']].find_one(
            {'_id': inserted_id})
        actual_top_location_val = next(
            (ll['value'] for ll in updated_sample_lp['locations'] if ll['deleted'] is False),
            'NOT FOUND'
        )
        self.assertEqual('NOT FOUND', actual_top_location_val)

    @classmethod
    def test_cleanup(self):
        # remove created label positions and attestation
        removed_count = self.mongodb_client[test_const.COLLECTIONS['label_position']].delete_many(
            {'_id': {'$in': self.inserted_label_positions}}).deleted_count
        self.log.info(f"Deleted {removed_count} sample label positions")
        removed_count = self.mongodb_client[test_const.COLLECTIONS['attestations']].delete_many(
            {'user_id': self.mock_data.qa_admin_user['_id']}).deleted_count
        self.log.info(f"Deleted {removed_count} attestations")

    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Label Position API test")
        # delete all mock data
        tearDownMockData(cls.mongodb_client)
        cls.test_cleanup()


if __name__ == '__main__':
    unittest.main()
