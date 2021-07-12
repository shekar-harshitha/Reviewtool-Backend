import unittest

from bson import ObjectId

import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
import mongomock
# system under test imports
from config import Config
from test.test_helper import set_logger, random_data_gen

sut_config = Config()
import constants as sut_const
import app.attestation.constants as mut_const
from app.attestation.models import (
    generate_attestation_dao, add_encounter_attestation, add_medical_record_attestation, add_attestation,
    add_delete_icd_label_attestation, add_update_icd_label_attestation, add_add_icd_label_attestation,
    get_attestation_dao_by_id, get_attestation_dao_by_meta_data, create_attestation_dao,
)
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
from manage import microservice_db as mongodb_client


class TestAttestationModels(unittest.TestCase):

    log = set_logger("Attestation Models Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up attestation models tests")
        cls.mock_data = setupMockData(mongodb_client)

    def test_add_encounter_attestation(self):
        # arrange:
        call_args = {
            'user_id': self.mock_data.qa_coder_user['_id'],
            'attestation_type': random_data_gen(str),
            'entity_id': self.mock_data.encounter_ids[0],
            'phase': random_data_gen(str),
            'labels': [],
        }
        # act:
        resp = add_encounter_attestation(**call_args)
        # assert:
        actual = mongodb_client['attestation'].find_one({'_id': ObjectId(resp)})
        call_args['type'] = call_args['attestation_type']
        call_args.pop('attestation_type')
        actual = {key: val for key, val in actual.items() if key in call_args.keys()}
        self.assertDictEqual(actual, call_args)

    def test_add_medical_record_attestation(self):
        # arrange:
        call_args = {
            'user_id': self.mock_data.qa_coder_user['_id'],
            'attestation_type': random_data_gen(str),
            'entity_id': self.mock_data.mr_ids[0],
            'phase': random_data_gen(str),
            'encounter_ids': self.mock_data.encounter_ids,
            'details': random_data_gen(dict)
        }
        # act:
        resp = add_medical_record_attestation(**call_args)
        # assert:
        actual = mongodb_client['attestation'].find_one({'_id': ObjectId(resp)})
        call_args['type'] = call_args['attestation_type']
        call_args.pop('attestation_type')
        actual = {key: val for key, val in actual.items() if key in call_args.keys()}
        self.assertDictEqual(actual, call_args)

    def test_add_attestation(self):
        # arrange:
        call_args = {
            'user_id': self.mock_data.qa_coder_user['_id'],
            'attestation_type': random_data_gen(str),
            'entity_id': self.mock_data.encounter_ids[0],
            'phase': random_data_gen(str),
            'comment': random_data_gen(str),
            'reason': random_data_gen(str)
        }
        # act:
        resp = add_attestation(**call_args)
        # assert:
        actual = mongodb_client['attestation'].find_one({'_id': ObjectId(resp)})
        call_args['type'] = call_args['attestation_type']
        call_args.pop('attestation_type')
        actual = {key: val for key, val in actual.items() if key in call_args.keys()}
        self.assertDictEqual(actual, call_args)

    def test_add_delete_icd_label_attestation(self):
        # arrange:
        call_args = {
            'user_id': self.mock_data.qa_coder_user['_id'],
            'entity_id': self.mock_data.encounter_ids[0],
            'labels': [],
            'comment': random_data_gen(str),
            'reason': random_data_gen(str),
        }
        # act:
        resp = add_delete_icd_label_attestation(**call_args)
        # assert:
        actual = mongodb_client['attestation'].find_one({'_id': ObjectId(resp)})
        # defaults
        call_args['type'] = "final-review-delete-icd-code"
        call_args['phase'] = "step-1"
        actual = {key: val for key, val in actual.items() if key in call_args.keys()}
        self.assertDictEqual(actual, call_args)

    def test_add_update_icd_label_attestation(self):
        # arrange:
        call_args = {
            'user_id': self.mock_data.qa_coder_user['_id'],
            'entity_id': self.mock_data.encounter_ids[0],
            'labels': [],
        }
        # act:
        resp = add_update_icd_label_attestation(**call_args)
        # assert:
        actual = mongodb_client['attestation'].find_one({'_id': ObjectId(resp)})
        # defaults
        call_args['type'] = "final-review-edit-icd-code"
        call_args['phase'] = "step-1"
        actual = {key: val for key, val in actual.items() if key in call_args.keys()}
        self.assertDictEqual(actual, call_args)

    def test_add_add_icd_label_attestation(self):
        # arrange:
        call_args = {
            'user_id': self.mock_data.qa_coder_user['_id'],
            'entity_id': self.mock_data.encounter_ids[0],
            'labels': [],
        }
        # act:
        resp = add_add_icd_label_attestation(**call_args)
        # assert:
        actual = mongodb_client['attestation'].find_one({'_id': ObjectId(resp)})
        # defaults
        call_args['type'] = "final-review-add-icd-code"
        call_args['phase'] = "step-1"
        actual = {key: val for key, val in actual.items() if key in call_args.keys()}
        self.assertDictEqual(actual, call_args)

    def test_get_attestation_dao_by_id(self):
        # arrange:
        attestation_id = self.mock_data.attestation_ids[0]
        # act:
        resp = get_attestation_dao_by_id(str(attestation_id))
        # assert:
        self.assertEqual(resp['_id'], attestation_id)

    def test_get_attestation_dao_by_meta_data(self):
        # arrange:
        entity_id = self.mock_data.attestation_mr_id
        attestation_type = 'final-review'
        # act:
        resp = get_attestation_dao_by_meta_data(
            entity_id=entity_id,
            attestation_type=attestation_type,
            return_latest=True
        )
        # assert:
        # NOTE: tied closely to test data and how it's inserted
        self.assertEqual(
            list(filter(lambda a: a['type'] == attestation_type, self.mock_data.attestations))[-1]['_id'],
            resp['_id']
        )

    def test_create_attestation_dao(self):
        # arrange:
        sample_attestation = self.mock_data.attestations[0]
        sample_attestation.pop('_id', None)
        # act:
        resp = create_attestation_dao(**sample_attestation)
        # assert:
        self.assertIsNotNone(mongodb_client['attestation'].find_one({'_id': ObjectId(resp)}))


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down attestation models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()