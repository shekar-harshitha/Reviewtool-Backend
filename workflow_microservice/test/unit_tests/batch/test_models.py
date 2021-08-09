import unittest
from datetime import datetime, timezone

from bson import ObjectId
from marshmallow import ValidationError

import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock

from app.medical_record.models import get_medical_records_without_output_reports, get_medical_records_by_status
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
# system under test imports
from config import Config
import re
sut_config = Config()
import constants as sut_const
import app.batch.constants as mut_const
from app.batch.models import (
    generate_batch,
    BatchDAO,
    add_batch, get_all_batches_daos, get_batch_dao_by_id, update_batch_dao, is_valid_batch_id,
    get_batches_by_batch_status_ids, get_batches_for_newly_completed_medical_records, get_batch_total_page_count,
    get_batch_training_data_dao,
)
from test.test_helper import (
    random_data_gen as rgen, set_logger,
)
from dataclasses import dataclass, asdict
from manage import microservice_db as mongodb_client


class TestBatchModels(unittest.TestCase):

    log = set_logger("Batch Models Tests")
    mock_data = None


    @classmethod
    def setUpClass(cls):
        """
        Setting up the following:
            - encounter model objects such as LabelDAO, PositionDAO ect.
        """
        cls.log.info("setting up batch models tests")
        cls.mock_data = setupMockData(mongodb_client)
        cls.get_batch_args = lambda: {
            'year': rgen(int),
            'plan': rgen(str),
            'provider': rgen(str),
            'customer': rgen(str),
            'priority': rgen(str),
            'batch_name': rgen(str),
            '_id': ObjectId(),
            'type': rgen(str),
            'metadata': {},
            'medical_records': []
        }

    def test_add_batch(self):
        # arrange
        gen_args = lambda: {
            'year': rgen(int),
            'plan': rgen(str),
            'provider': rgen(str),
            'customer': rgen(str),
            'priority': rgen(str),
            'batch_name': 'iQuarticQualityAssurance__test_add_batch',
            'type': rgen(str),
        }
        call_args = gen_args()
        # act
        result = add_batch(**call_args)
        # assert
        db_item = mongodb_client[mut_const.BATCHES_COLLECTION].find_one({'batch_name': call_args['batch_name']})
        self.assertEqual(str(db_item['_id']), result)

    def test_get_all_batches_daos(self):
        # arrange
        batches = list(mongodb_client[mut_const.BATCHES_COLLECTION].find())
        subtests = [
            {
                'pagination': {'order': '', 'order_by': '', 'off_set': 2, 'page': 1},
                'expected_pagination_resp': {
                    'page': 1,
                    'results_per_page': 2,
                    'total_results': mongodb_client['batches'].find().count()
                }
            },
            {
                'pagination': None,
                'expected_pagination_resp': {'total_results': len(batches)}
            }
        ]
        for subtest in subtests:
            with self.subTest(**subtest):
                pagination = subtest['pagination']
                expected_pagination_resp = subtest['expected_pagination_resp']
                # act:
                resp = get_all_batches_daos(pagination)
                self.assertDictEqual(expected_pagination_resp, resp[1])

    def test_get_batch_dao_by_id(self):
        # arrange
        batch_id = str(self.mock_data.batch_id)
        # act
        resp = get_batch_dao_by_id(batch_id)
        # assert
        self.assertEqual(batch_id, str(resp['_id']))

    def test_update_batch_dao(self):
        # arrange
        raw_batch = self.mock_data.batch
        raw_batch['year'] = 1999
        # act
        resp = update_batch_dao(raw_batch)
        # assert
        updated_batch = mongodb_client[mut_const.BATCHES_COLLECTION].find_one({'_id': resp})
        self.assertEqual(1999, updated_batch['year'])

    def test_is_valid_batch_id(self):
        # arrange
        subtests = [
            {'batch_id': 'random_string', 'raise_ex': False, 'return_val': None, 'throw': True},
            {'batch_id': ObjectId(), 'raise_ex': False, 'return_val': False, 'throw': False},
            {'batch_id': ObjectId(), 'raise_ex': True, 'return_val': None, 'throw': True},
            {'batch_id': self.mock_data.batch_id, 'raise_ex': False, 'return_val': True, 'throw': False},
        ]
        for subtest in subtests:
            with self.subTest(**subtest):
                batch_id = subtest['batch_id']
                raise_ex = subtest['raise_ex']
                return_val = subtest['return_val']
                throw = subtest['throw']
                if throw:
                    with self.assertRaises(ValidationError):
                        is_valid_batch_id(batch_id, raise_ex)
                else:
                    # act
                    res = is_valid_batch_id(batch_id, raise_ex)
                    # assert
                    self.assertEqual(res, return_val)

    def test_get_batches_by_batch_status_ids(self):
        # arrange
        subtests = [
            {'workflows': ['New'], 'res_len': 1},
            {'workflows': ['Submitted'], 'res_len': 0},
        ]
        for subtest in subtests:
            with self.subTest(**subtest):
                workflows = subtest['workflows']
                res_len = subtest['res_len']
                workflow_ids = [
                    str(mongodb_client['workflows'].find_one({'label': label})['_id'])
                    for label in workflows
                ]
                res = get_batches_by_batch_status_ids(workflow_ids)
                # filter to test batches
                r = re.compile('^iQuarticQualityAssurance')
                res = list(filter(lambda b: r.match(b['batch_name']), res))
                self.assertEqual(res_len, len(list(res)))

    def test_get_batches_for_newly_completed_medical_records(self):
        # arrange
        complete_workflow_id = str(mongodb_client['workflows'].find_one({'label': 'Complete'})['_id'])
        rejected_workflow_id = str(mongodb_client['workflows'].find_one({'label': 'Rejected'})['_id'])
        # act
        res = get_batches_for_newly_completed_medical_records(complete_workflow_id, rejected_workflow_id)
        # assert
        res = list(res)
        # TODO: build out test data to capture better scenario for this test
        self.assertEqual(0, len(res))

    def test_get_batch_total_page_count(self):
        # arrange:
        batch_id = str(self.mock_data.batch_id)
        # act:
        res = get_batch_total_page_count(batch_id)
        # assert:
        self.assertEqual(8, res)

    def test_get_batch_training_data(self):
        # arrange:
        batch_id = str(self.mock_data.batch_id)
        # act:
        res = get_batch_training_data_dao(batch_id)
        # assert:
        # NOTE: tightly coupled to expected test data below
        expected = [
            {'recordName': 'Edited.pdf', 'text': 'v1', 'isValid': 'no', 'label': 'TestingLabel_1', 'type': 'vr', 'start': '3', 'end': '4', 'pageNumber': 1, 'pageContent': ['TestingInc test performed']},
            {'recordName': 'Edited.pdf', 'text': 'v1', 'isValid': 'no', 'label': 'TestingLabel_1', 'type': 'vr', 'start': '3', 'end': '4', 'pageNumber': 1, 'pageContent': ['TestingInc test performed']},
            {'recordName': 'Edited.pdf', 'text': 'mick', 'isValid': 'yes', 'label': 'TestingLabel_1', 'type': 'vr', 'start': '3', 'end': '4', 'pageNumber': 2, 'pageContent': ['TestingInc regression test performed 2']},
            {'recordName': 'Edited.pdf', 'text': 'v1', 'isValid': None, 'label': 'TestingLabel_1', 'type': 'vr', 'start': '3', 'end': '4', 'pageNumber': 2, 'pageContent': ['TestingInc regression test performed 2']},
            {'recordName': 'Edited.pdf', 'text': 'v1', 'isValid': None, 'label': 'TestingLabel_1', 'type': 'vr', 'start': '3', 'end': '4', 'pageNumber': 3, 'pageContent': ['TestingInc regression test performed 3']},
            {'recordName': 'Edited.pdf', 'text': 'v1', 'isValid': 'no', 'label': 'TestingLabel_1', 'type': 'vr', 'start': '3', 'end': '4', 'pageNumber': 1, 'pageContent': ['TestingInc test performed']},
            {'recordName': 'Edited.pdf', 'text': 'v1', 'isValid': 'no', 'label': 'TestingLabel_1', 'type': 'vr', 'start': '3', 'end': '4', 'pageNumber': 1, 'pageContent': ['TestingInc test performed']},
            {'recordName': 'Edited.pdf', 'text': 'mick', 'isValid': 'yes', 'label': 'TestingLabel_1', 'type': 'vr', 'start': '3', 'end': '4', 'pageNumber': 2, 'pageContent': ['TestingInc regression test performed 2']},
            {'recordName': 'Edited.pdf', 'text': 'v1', 'isValid': None, 'label': 'TestingLabel_1', 'type': 'vr', 'start': '3', 'end': '4', 'pageNumber': 2, 'pageContent': ['TestingInc regression test performed 2']},
            {'recordName': 'Edited.pdf', 'text': 'v1', 'isValid': None, 'label': 'TestingLabel_1', 'type': 'vr', 'start': '3', 'end': '4', 'pageNumber': 3, 'pageContent': ['TestingInc regression test performed 3']},
            {'recordName': 'Edited.pdf', 'text': 'app', 'isValid': 'yes', 'label': 'A021', 'type': 'icd', 'start': '3', 'end': '4', 'pageNumber': 1, 'pageContent': ['TestingInc test performed'], 'cc': 2, 'plan': 'Commercial'},
            {'recordName': 'Edited.pdf', 'text': 'app', 'isValid': 'yes', 'label': 'A021', 'type': 'icd', 'start': '3', 'end': '4', 'pageNumber': 1, 'pageContent': ['TestingInc test performed'], 'cc': 2, 'plan': 'Commercial'},
            {'recordName': 'Edited.pdf', 'text': 'v3', 'isValid': 'yes', 'label': 'Encounter_Start', 'type': 'vr', 'start': 1, 'end': 2, 'pageNumber': 1, 'pageContent': ['TestingInc test performed']},
            {'recordName': 'Edited.pdf', 'text': 'v3', 'isValid': 'yes', 'label': 'Encounter_Start', 'type': 'vr', 'start': 1, 'end': 2, 'pageNumber': 1, 'pageContent': ['TestingInc test performed']},
            {'recordName': 'Edited.pdf', 'text': 'v4', 'isValid': 'yes', 'label': 'Encounter_End', 'type': 'vr', 'start': 1, 'end': 2, 'pageNumber': 1, 'pageContent': ['TestingInc test performed']},
            {'recordName': 'Edited.pdf', 'text': 'v4', 'isValid': 'yes', 'label': 'Encounter_End', 'type': 'vr', 'start': 1, 'end': 2, 'pageNumber': 1, 'pageContent': ['TestingInc test performed']}
        ]
        for e, a in zip(expected, list(res)):
            self.assertDictEqual(e, a)

    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down batch models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()