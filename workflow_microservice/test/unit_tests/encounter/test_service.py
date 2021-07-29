import unittest

from bson import ObjectId

import test.constants as tc
from app.label_position.service import LabelPosition, generate_label_position
from config import Config
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
from unittest.mock import patch, Mock, call, MagicMock

from app.encounter.models import (
    generate_encounter,
)
from test.test_helper import (
    return_mock_args, set_logger
)
import app.encounter.constants as mut_const
from dataclasses import asdict
from app.encounter.service import (
    generate_encounter,
    Encounter,
    Label,
    create_encounter,
    string_to_date_parser,
    get_vr_meta_data,
    get_icd_meta_data,
    get_encounter_by_id, get_label_position_data, human_name_parser, get_encounters_by_medical_record_id,
    update_encounter_validation, update_encounter_labels, update_encounter, get_label_data_by_encounter_id,
)
from app.label.service import (
    LabelLocation,
)
from app.icd_model_mapping.service import (
    ICDLabelMetaData,
)
from app.medical_record.service import MedicalRecord
from manage import microservice_db as mongodb_client

class TestEncounterService(unittest.TestCase):

    log = set_logger("Authentication Models Tests")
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
        cls.mock_data = setupMockData(mongodb_client)
        # mock dataclasses
        cls.mock_icd_label_metadata = ICDLabelMetaData(
            _id='',
            icd_code='FAKE',
            description='fake desc',
            cc='fake cc',
            year='1999',
            plan='Commercial',
            v21=None,
            v22=None,
            v23=None,
            v24=None,
            v05=None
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
        cls.mock_encounter = Encounter(
            _id=str(cls.mock_data.encounter_ids[0]),
            medical_record_id=cls.mock_data.mr_ids[0],
            is_valid='yes',
            confidence_score=1.0,
        )
        cls.mock_medical_record = MedicalRecord(
            _id=str(cls.mock_data.mr_ids[0]),
            file_name="MockMR",
            s3_url='s3',
            batch_id=str(cls.mock_data.batch_id)
        )


    def test_generate_encounter(self):
        # arrange
        expected_encounter = Encounter(
            medical_record_id='',
            is_valid='yes',
            _id='',
            confidence_score=0.,
        )
        # act
        actual_encounter = generate_encounter(
            medical_record_id='',
            is_valid='yes',
            _id='',
        )
        # assert
        actual = asdict(actual_encounter)
        expected = asdict(expected_encounter)
        self.assertDictEqual(actual,expected)


    @patch('app.encounter.service.get_medical_record_by_id')
    @patch('app.encounter.service.get_encounter_by_id')
    @patch('app.encounter.service.validate_encounter_label')
    @patch('app.encounter.service.passthrough')
    @patch('app.encounter.service.add_encounter')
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
                'mock_create_vr_report_entry': MagicMock(),
                'mock_save_create_encounter_label_locations': MagicMock(),
            },
            'mock_get_medical_record_by_id': self.mock_medical_record,
            'mock_validate_encounter_label': ([self.mock_label], self.mock_label, self.mock_label),
            'mock_get_encounter_by_id': self.mock_encounter,
            'mock_add_encounter': self.mock_data.encounter_ids[0],
        }
        call_args = {
            'medical_record_id':self.mock_data.mr_ids[0],
            'confidence_score':.123,
            'label_positions':[]
        }
        mock_passthrough.return_value = (
            stub_returns['import_returns']['mock_workflow_id_from_workflow_collection'],
            stub_returns['import_returns']['mock_add_or_update_encounter_status'],
            stub_returns['import_returns']['mock_create_vr_report_entry'],
            stub_returns['import_returns']['mock_save_create_encounter_label_locations'],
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
            call_args['label_positions'],
            call_args['medical_record_id'],
            False,
            True
        )
        mock_add_encounter.assert_called_with(
            stub_returns['mock_get_medical_record_by_id']._id,
            call_args['confidence_score'],
        )
        stub_returns['import_returns']['mock_save_create_encounter_label_locations'].assert_called_with(
            stub_returns['mock_get_medical_record_by_id']._id,
            stub_returns['mock_add_encounter'],
            stub_returns['mock_validate_encounter_label'][1],
            stub_returns['mock_validate_encounter_label'][2],
            [label for label in stub_returns['mock_validate_encounter_label'][0]]
        )


    @patch('app.encounter.service.human_name_parser')
    @patch('app.encounter.service.string_to_date_parser')
    @patch('app.encounter.service.get_label_position_data')
    def test_get_vr_meta_data(self,
        mock_get_label_position_data,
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
        mock_get_label_position_data.side_effect = stub_returns['mock_get_label_data']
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
            call('Patient_Name'),
            call('Provider_Name')
        ])


    @unittest.skip('need to fix test case')
    @patch('app.encounter.service.passthrough')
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


    @patch('app.encounter.service.passthrough')
    @patch('app.encounter.service.get_id_for_label_name')
    @patch('app.encounter.service.get_label_position')
    def test_get_label_position_data(self, mock_get_label_position, mock_get_id_for_label_name, mock_passthrough):
        # arrange
        call_args = {
            'encounter_id': str(self.mock_data.encounter_ids[0]),
            'label_name': 'mock label name',
        }
        mock_get_ocr_page_number = MagicMock()
        mock_passthrough.return_value = (mock_get_ocr_page_number)
        stub_returns = {
            'mock_get_ocr_page_number': 5,
            'mock_get_id_for_label_name': 'mock id',
        }
        mock_get_ocr_page_number.return_value = stub_returns['mock_get_ocr_page_number']
        mock_get_id_for_label_name.return_value = stub_returns['mock_get_id_for_label_name']
        mock_get_label_position.return_value = self.mock_label
        # act
        label_data_resp = get_label_position_data(**call_args)
        # assert
        mock_get_label_position.assert_called_with(
            encounter_id=call_args['encounter_id'],
            label_id=stub_returns['mock_get_id_for_label_name'],
            deleted=False
        )
        mock_get_id_for_label_name.assert_called_with(call_args['label_name'])
        self.assertEqual(self.mock_label.is_valid,label_data_resp['is_valid'])
        self.assertEqual(self.mock_label.deleted,label_data_resp['deleted'])
        self.assertEqual(self.mock_label.locations[0].value,label_data_resp['value'])


    @patch('app.encounter.service.get_encounter_dao_by_id')
    @patch('app.encounter.service.generate_encounter')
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

    def test_get_encounters_by_medical_record_id(self):
        # arrange:
        self.mock_data = resetMockData(mongodb_client)
        batch_id = self.mock_data.mrs[0]['batch_id']
        medical_record_id = self.mock_data.mr_ids[0]
        # act:
        encounter_resp = get_encounters_by_medical_record_id(
            medical_record_id,
            get_status=True,
            get_details=True,
            get_vr_report_data=True,
            filter_non_valid=True,
            sort_by_location=False
        )
        # assert:
        self.maxDiff = None
        # TODO: setup test data better to be able to set sort_by_location to True
        # NOTE: heavily tied to test data
        expected_resp = [
            {
                # 'id': None,
                'medical_record_id': medical_record_id,
                'is_valid': 'yes',
                'confidence_score': 0.123,
                # 'state_id': None,
                'assigned_id': -1,
                'vr_details': {
                    'batch_id': batch_id,
                    'medical_record_id': medical_record_id,
                    'file_name': 'Edited.pdf',
                    'page_count': 4,
                    'patient_name': '',
                    'patient_name_page': '',
                    'patient_date_of_birth': '',
                    'patient_date_of_birth_page': '',
                    'patient_provider_name': '',
                    'patient_provider_name_page': '',
                    'patient_provider_credential': '',
                    'patient_provider_credential_page': '',
                    'patient_provider_signature': 'N',
                    'patient_provider_signature_page': '',
                    'patient_dos': '',
                    'patient_dos_page': ''
                },
                'vr_report': None
            },
            {
                # '_id': None,
                'medical_record_id': medical_record_id,
                'is_valid': 'yes',
                'confidence_score': 0.123,
                # 'state_id': None,
                'assigned_id': -1,
                'vr_details': {
                    'batch_id': batch_id,
                    'medical_record_id': medical_record_id,
                    'file_name': 'Edited.pdf',
                    'page_count': 4,
                    'patient_name': '',
                    'patient_name_page': '',
                    'patient_date_of_birth': '',
                    'patient_date_of_birth_page': '',
                    'patient_provider_name': '',
                    'patient_provider_name_page': '',
                    'patient_provider_credential': '',
                    'patient_provider_credential_page': '',
                    'patient_provider_signature': 'N',
                    'patient_provider_signature_page': '',
                    'patient_dos': '',
                    'patient_dos_page': ''
                },
                'vr_report': None
            }
        ]
        for expected, actual in zip(expected_resp, encounter_resp):
            actual = asdict(actual)
            del actual['_id']
            del actual['state_id']
            # TODO need to update assertion on vr_report
            actual['vr_report'] = None
            self.assertDictEqual(expected, actual)

    def test_update_encounter_validation(self):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        is_valid = 'no'
        encounter_id = self.mock_data.encounter_ids[0]
        # act:
        update_encounter_validation(encounter_id, is_valid=is_valid)
        # assert
        encounter_is_valid = mongodb_client['encounters'].find_one({'_id': encounter_id})['is_valid']
        label_position_encounter_boundaries = [lp['is_valid'] for lp in mongodb_client['label_position'].find({
            'encounter_id': encounter_id,
            'boundary': {'$in': ['start_page', 'end_page']}
        })]
        self.assertEqual(is_valid, encounter_is_valid)
        for eb_is_valid in label_position_encounter_boundaries:
            self.assertEqual(is_valid, eb_is_valid)

    def test_update_encounter_labels(self):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        encounter_id = self.mock_data.encounter_ids[0]
        medical_record_id = self.mock_data.encounter_mr_id
        service = 'vr'
        sample_label_id = mongodb_client['labels'].find_one({'label': 'Patient_Name'})['_id']
        sample_page_id = mongodb_client['pages'].find_one({'medical_record_id': medical_record_id})['_id']
        sample_labels = [
            {
                "label_id": sample_label_id,
                "is_valid":"yes",
                "locations":[
                    {
                        "page_id": sample_page_id,
                        "start_idx": 3166,
                        "end_idx": 3174,
                        "value": "crease g",
                        "deleted": False,
                    }
                ]
            }
        ]
        user_id = self.mock_data.qa_admin_user['_id']
        # act:
        update_encounter_labels(encounter_id, service, sample_labels, user_id)
        # assert:
        added_label_ids = [sl['label_id'] for sl in sample_labels]
        updated_labels = list(mongodb_client['label_position'].find({
            'encounter_id': encounter_id,
            'label_id': {'$in': added_label_ids}
        }))
        self.assertEqual(len(added_label_ids), len(updated_labels))

    @patch('app.encounter.service.update_encounter_dao')
    def test_update_encounter(self, mock_update_encounter_dao):
        # arrange:
        encounter = self.mock_data.encounters[0]
        encounter['confidence_score'] = .99
        mock_update_encounter_dao.return_value = encounter['_id']
        encounter_obj = Encounter(**encounter)
        # act:
        update_encounter(encounter_obj)
        # assert:
        mock_update_encounter_dao.assert_called_once_with(asdict(encounter_obj))

    @patch('app.encounter.service.get_label_position')
    def test_get_label_data_by_encounter_id(self, mock_get_label_position):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        encounter_id = self.mock_data.encounter_ids[0]
        mock_label = mongodb_client['label_position'].find_one({
            'encounter_id': encounter_id,
            'boundary': 'start_page'
        })
        mock_get_label_position.return_value = generate_label_position(**mock_label)
        # act:
        label_data_resp = get_label_data_by_encounter_id(encounter_id, mock_label['_id'])
        # assert:
        self.assertEqual(label_data_resp['label_id'], str(mock_label['label_id']))

    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()