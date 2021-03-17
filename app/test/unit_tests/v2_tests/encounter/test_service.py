import unittest

from marshmallow import ValidationError

from logger import BaseLogger
import test.constants as tc
from config import Config
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
from parameterized import parameterized
import mongomock
from unittest.mock import patch, Mock, call, MagicMock

from v2.encounter.models import (
    generate_encounter,
)
from v2.label.models import (
    LabelDAO, generate_label
)
from test.test_helper import (
    return_mock_args
)
import constants as sut_const
import v2.encounter.constants as mut_const
from dataclasses import dataclass, field, asdict
from bson import ObjectId
import json
from v2.encounter.service import (
    generate_encounter,
    Encounter,
    Position,
    Attestation,
    Label,
    create_encounter,
    string_to_date_parser,
    remove_non_alphabetic_chars_from_string,
    get_vr_meta_data,
    get_icd_meta_data,
    get_label_data,
    get_encounter_by_id,
)
from v2.label.service import (
    LabelLocation,
)
from v2.icd_model_mapping.service import (
    ICDLabelMetaData,
)
from test.unit_tests.v2_tests.encounter.test_data import (
    test_strings, test_dates
)
from v2.medical_record.service import MedicalRecord


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('v2.encounter.models.db',mongodb_client)
class TestAuthenticationApi(unittest.TestCase):

    log = BaseLogger("Authentication Models Tests")
    users_collection = tc.COLLECTIONS['users']
    sut_config = Config()
    mock_data = None


    @classmethod
    def setUpClass(cls):
        """
        Setting up the following:
            - mock data into mock database
            - encounter model objects such as LabelDAO, PositionDAO ect.
        """
        cls.log.info("setting up authentication models tests")
        cls.mock_data = setupMockData(mongodb_client,True)
        # mock dataclasses
        cls.mock_icd_label_metadata = ICDLabelMetaData(
            _id='',
            icd_code='FAKE',
            description='fake desc',
            cc='fake cc',
            year='1999'
        )
        cls.mock_label_location = LabelLocation(
            page_id=str(cls.mock_data.ocr_ids[0]),
            start_idx=1,
            end_idx=2,
            value='mock label location'
        )
        cls.mock_label = Label(
            label_id=cls.mock_data.label_ids[0],
            locations=[cls.mock_label_location],
            is_valid='yes',
            deleted=False,
        )
        cls.mock_position = Position(
            start_page=cls.mock_label,
            end_page=cls.mock_label
        )
        cls.mock_attestation = Attestation(
            _id=str(cls.mock_data.encounter_ids[0]),
            labels=[],
            encounter_ids=[],
            user_id=cls.mock_data.qa_admin_user['_id'],
            phase='testing',
            entity_id=cls.mock_data.mr_ids[0],
            comment='nothing to say',
            type='unit',
            reason='NA'
        )
        cls.mock_encounter = Encounter(
            _id=str(cls.mock_data.encounter_ids[0]),
            medical_record_id=cls.mock_data.mr_ids[0],
            positions=cls.mock_position,
            is_valid='yes',
            vr_recognition_labels=[cls.mock_label],
            vr_attestations=[cls.mock_attestation],
            icd_recognition_labels=[cls.mock_label],
            icd_attestations=[cls.mock_attestation],
            confidence_score=1.0,
        )
        cls.mock_medical_record = MedicalRecord(
            _id=str(cls.mock_data.mr_ids[0]),
            medical_record_name="MockMR",
            s3_url='s3',
            batch_id=str(cls.mock_data.batch_id)
        )


    @patch('v2.encounter.service.generate_attestation')
    @patch('v2.encounter.service.generate_label')
    def test_generate_encounter(self,mock_generate_label,mock_generate_attestation):
        # arrange
        mock_generate_label.return_value = self.mock_label
        mock_generate_attestation.return_value = self.mock_attestation
        subtest_args = [
            # vr_recognition_labels,vr_attestations,icd_recognition_labels,icd_attestations
            (None, None, None, None),
            ([{}], [{}], [{}], [{}],)
        ]
        for vr_recognition_labels,vr_attestations,icd_recognition_labels,icd_attestations in subtest_args:
            with self.subTest(
                    vr_recognition_labels=vr_recognition_labels,
                    vr_attestations=vr_attestations,
                    icd_recognition_labels=icd_recognition_labels,
                    icd_attestations=icd_attestations):
                expected_encounter = Encounter(
                    medical_record_id='',
                    positions=asdict(self.mock_position),
                    is_valid='yes',
                    _id='',
                    vr_recognition_labels=[] if vr_recognition_labels is None else [self.mock_label],
                    vr_attestations=[] if vr_attestations is None else [self.mock_attestation],
                    icd_recognition_labels=[] if icd_recognition_labels is None else [self.mock_label],
                    icd_attestations=[] if icd_attestations is None else [self.mock_attestation],
                    confidence_score=0.,
                )
                # act
                actual_encounter = generate_encounter(
                    medical_record_id='',
                    positions=asdict(self.mock_position),
                    is_valid='yes',
                    _id='',
                    vr_attestations=vr_recognition_labels,
                    vr_recognition_labels=vr_attestations,
                    icd_recognition_labels=icd_recognition_labels,
                    icd_attestations=icd_attestations
                )
                # assert
                self.assertEqual(mock_generate_label.call_count,
                                 (0 if vr_recognition_labels is None else len(vr_recognition_labels)) +
                                 (0 if icd_recognition_labels is None else len(icd_recognition_labels)))
                self.assertEqual(mock_generate_attestation.call_count,
                                 (0 if vr_attestations is None else len(vr_attestations)) +
                                 (0 if icd_attestations is None else len(icd_attestations)))
                actual = asdict(actual_encounter)
                expected = asdict(expected_encounter)
                self.assertDictEqual(actual,expected)


    @patch('v2.encounter.service.get_medical_record_by_id')
    @patch('v2.encounter.service.get_encounter_by_id')
    @patch('v2.encounter.service.validate_encounter_label')
    @patch('v2.encounter.service.passthrough')
    @patch('v2.encounter.service.add_encounter')
    def test_create_encounter(self,
        mock_add_encounter,
        mock_passthrough,
        mock_validate_encounter_label,
        mock_get_encounter_by_id,
        mock_get_medical_record_by_id,
    ):
        # arrange
        stub_returns = {
            'import_returns': {
                'mock_workflow_id_from_workflow_collection': MagicMock(),
                'mock_add_or_update_encounter_status': MagicMock(),
                'mock_create_vr_report_entry': MagicMock()
            },
            'mock_get_medical_record_by_id': self.mock_medical_record,
            'mock_validate_encounter_label': ([self.mock_label], self.mock_label, self.mock_label),
            'mock_get_encounter_by_id': self.mock_encounter,
            'mock_add_encounter': self.mock_data.encounter_ids[0],
        }
        call_args = {
            'medical_record_id':self.mock_data.mr_ids[0],
            'confidence_score':.123,
            'vr_recognition_labels':[]
        }
        mock_passthrough.return_value = (
            stub_returns['import_returns']['mock_workflow_id_from_workflow_collection'],
            stub_returns['import_returns']['mock_add_or_update_encounter_status'],
            stub_returns['import_returns']['mock_create_vr_report_entry'],
        )
        mock_get_medical_record_by_id.return_value = stub_returns['mock_get_medical_record_by_id']
        mock_validate_encounter_label.return_value = stub_returns['mock_validate_encounter_label']
        mock_get_encounter_by_id.return_value = stub_returns['mock_get_encounter_by_id']
        mock_add_encounter.return_value = stub_returns['mock_add_encounter']
        # act
        encounter_resp = create_encounter(**call_args)
        # assert
        self.assertDictEqual(encounter_resp,asdict(self.mock_encounter))
        mock_validate_encounter_label.assert_called_with(
            call_args['vr_recognition_labels'],
            call_args['medical_record_id'],
            False,
            True
        )
        mock_add_encounter.assert_called_with(
            stub_returns['mock_get_medical_record_by_id']._id,
            call_args['confidence_score'],
            asdict(stub_returns['mock_validate_encounter_label'][1]),
            asdict(stub_returns['mock_validate_encounter_label'][2]),
            [asdict(label) for label in stub_returns['mock_validate_encounter_label'][0]]
        )


    @patch('v2.encounter.service.remove_non_alphabetic_chars_from_string')
    @patch('v2.encounter.service.string_to_date_parser')
    @patch('v2.encounter.service.get_label_data')
    def test_get_vr_meta_data(self,
        mock_get_label_data,
        mock_string_to_date_parser,
        mock_remove_non_alphabetic_chars_from_string
    ):
        # arrange
        call_args = {
            'encounter':self.mock_encounter,
            'medical_record':self.mock_medical_record
        }
        def mock_get_label_data_fn(*args):
            attr = args[1]
            if attr in ['Patient_Name',
                        'Patient_DOB',
                        'Provider_Name',
                        'Provider_Credential',
                        'Provider_Signature',
                        'DOS']:
                return {mut_const.PAGE_NUMBER:1,mut_const.VALUE:attr}
            else:
                return {mut_const.PAGE_NUMBER:-1,mut_const.VALUE:None}
        stub_returns = {
            'mock_get_label_data': mock_get_label_data_fn,
            'mock_string_to_date_parser': return_mock_args,
            'mock_remove_non_alphabetic_chars_from_string': return_mock_args,
        }
        mock_get_label_data.side_effect = stub_returns['mock_get_label_data']
        mock_string_to_date_parser.side_effect = stub_returns['mock_string_to_date_parser']
        mock_remove_non_alphabetic_chars_from_string.side_effect = stub_returns['mock_remove_non_alphabetic_chars_from_string']
        # act
        vr_meta_data_resp = get_vr_meta_data(**call_args)
        # assert
        self.assertEqual(str(call_args['medical_record'].batch_id), str(vr_meta_data_resp['batch_id']))
        self.assertEqual(str(call_args['medical_record']._id), str(vr_meta_data_resp['medical_record_id']))
        self.assertEqual(1, vr_meta_data_resp['patient_name_page'])
        self.assertEqual("Patient_Name", vr_meta_data_resp['patient_name'])
        mock_string_to_date_parser.assert_has_calls([
            call('Patient_DOB'),
            call('DOS'),
        ])
        mock_remove_non_alphabetic_chars_from_string.assert_has_calls([
            call("Patient_Name"),
            call('Provider_Name'),
            call('Provider_Credential'),
            call('Provider_Signature'),
        ])


    @unittest.skip('need to fix test case')
    @patch('v2.encounter.service.passthrough')
    def test_get_icd_meta_data(self,mock_passthrough,):
        # arrange
        mock_encounter = MagicMock(Encounter)
        call_args = {
            'encounter': mock_encounter,
            'medical_record': self.mock_medical_record
        }
        mock_get_ocr_page_number = MagicMock()
        mock_get_icd_meta_data_by_id = MagicMock()
        mock_passthrough.return_value = (mock_get_ocr_page_number,mock_get_icd_meta_data_by_id)
        stub_returns = {
            'mock_encounter.get_labels':[self.mock_label,self.mock_label],
            'mock_get_ocr_page_number': 5,
            'mock_get_icd_meta_data_by_id': self.mock_icd_label_metadata
        }
        call_args['encounter'].get_labels.return_value =  stub_returns['mock_encounter.get_labels']
        mock_get_ocr_page_number.return_value = stub_returns['mock_get_ocr_page_number']
        mock_get_icd_meta_data_by_id.return_value = stub_returns['mock_get_icd_meta_data_by_id']
        # act
        icd_meta_data_resp = get_icd_meta_data(**call_args)
        # assert
        mock_get_icd_meta_data_by_id.assert_has_calls([
            call(stub_returns['mock_encounter.get_labels'][0].label_id),
            call(stub_returns['mock_encounter.get_labels'][1].label_id)
        ])
        mock_get_ocr_page_number.assert_has_calls([
            call(stub_returns['mock_encounter.get_labels'][0].locations[0].page_id),
            call(stub_returns['mock_encounter.get_labels'][1].locations[0].page_id)
        ])
        self.assertEqual(2, len(icd_meta_data_resp))
        self.assertEqual(call_args['medical_record'].batch_id, icd_meta_data_resp[0]['batch_id'])
        self.assertEqual(stub_returns['mock_get_ocr_page_number'], icd_meta_data_resp[0]['icd_code_page'])
        self.assertEqual(stub_returns['mock_get_icd_meta_data_by_id'].icd_code, icd_meta_data_resp[0]['icd_code'])


    @patch('v2.encounter.service.passthrough')
    @patch('v2.encounter.service.get_id_for_label_name')
    def test_get_label_data(self,mock_get_id_for_label_name,mock_passthrough):
        # arrange
        mock_encounter = MagicMock(Encounter)
        call_args = {
            'encounter': mock_encounter,
            'label_name': 'mock label name',
            'is_icd_code': True
        }
        mock_get_ocr_page_number = MagicMock()
        mock_passthrough.return_value = (mock_get_ocr_page_number)
        stub_returns = {
            'mock_encounter.get_label': self.mock_label,
            'mock_get_ocr_page_number': 5,
            'mock_get_id_for_label_name': 'mock id',
        }
        call_args['encounter'].get_label.return_value = stub_returns['mock_encounter.get_label']
        mock_get_ocr_page_number.return_value = stub_returns['mock_get_ocr_page_number']
        mock_get_id_for_label_name.return_value = stub_returns['mock_get_id_for_label_name']
        # act
        label_data_resp = get_label_data(**call_args)
        # assert
        call_args['encounter'].get_label.assert_called_with(stub_returns['mock_get_id_for_label_name'],call_args['is_icd_code'])
        mock_get_id_for_label_name.assert_called_with(call_args['label_name'])
        self.assertEqual(stub_returns['mock_encounter.get_label'].is_valid,label_data_resp['is_valid'])
        self.assertEqual(stub_returns['mock_encounter.get_label'].deleted,label_data_resp['deleted'])
        self.assertEqual(stub_returns['mock_encounter.get_label'].locations[0].value,label_data_resp['value'])


    @patch('v2.encounter.service.get_encounter_dao_by_id')
    @patch('v2.encounter.service.generate_encounter')
    def test_get_encounter_by_id(self,mock_generate_encounter, mock_get_encounter_dao_by_id):
        # arrange
        call_args = {
            '_id':'mock id',
            'return_raw': False,
            'get_status': True,
            'get_vr_details':True
        }
        stub_returns = {
            'mock_generate_encounter': MagicMock(Encounter),
            'mock_get_encounter_dao_by_id':self.mock_data.encounters[0]
        }
        mock_get_encounter_dao_by_id.return_value = stub_returns['mock_get_encounter_dao_by_id']
        mock_generate_encounter.return_value = stub_returns['mock_generate_encounter']
        # act
        actual = get_encounter_by_id(**call_args)
        # assert
        stub_returns['mock_generate_encounter'].get_current_status.assert_called_once()
        stub_returns['mock_generate_encounter'].get_vr_details.assert_called_once()
        self.assertEqual(stub_returns['mock_generate_encounter'],actual)


    @parameterized.expand(test_dates)
    def test_string_to_date_parser(self, test_date, expected_result):
        """
        Testing v2.encounter.service.string_to_date_parser
        """
        self.log.info(f"Testing with string: {test_date} and expected result: {expected_result}")
        ret = string_to_date_parser(test_date)
        self.assertEqual(expected_result, ret)


    @parameterized.expand(test_strings)
    def test_remove_non_alphabetic_chars_from_string(self, test_string, expected_result):
        """
        Testing v2.encounter.service.remove_non_alphabetic_chars_from_string
        """
        self.log.info(f"Testing with string: {test_string} and expected result: {expected_result}")
        ret = remove_non_alphabetic_chars_from_string(test_string)
        self.assertEqual(expected_result, ret)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()