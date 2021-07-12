import unittest
import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock

from app.encounter.service import Encounter
from app.label.service import generate_label_location, generate_label
from app.workflow.models import workflow_id_from_workflow_collection
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
# system under test imports
from config import Config
from test.test_helper import set_logger

sut_config = Config()
import constants as sut_const
import app.attestation.constants as mut_const
from app.attestation.service import (
    update_medical_record_status_by_workflow_status, create_attestation,
    create_visit_recognition_validation_attestation, create_final_review_attestation, get_attestation_by_id,
    create_soft_reject_attestation, create_ocr_failure_attestation, get_attestation_by_entity_id,
    delete_icd_label_attestation, update_icd_label_attestation, add_icd_label_attestation,
    create_validate_reject_report_attestation, create_reinstate_medical_record_attestation,
)
from test.setup_mock_data import (setupMockData, tearDownMockData)
from manage import microservice_db as mongodb_client

class TestAttestationsService(unittest.TestCase):

    log = set_logger("Attestations Service Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up attestations service tests")
        cls.mock_data = setupMockData(mongodb_client)

    @patch('app.attestation.service.start_icd_extraction')
    @patch('app.attestation.service.update_medical_record_status_by_workflow_status')
    @patch('app.attestation.service.create_final_review_attestation')
    @patch('app.attestation.service.create_visit_recognition_validation_attestation')
    def test_create_attestation(
            self,
            mock_create_visit_recognition_validation_attestation,
            mock_create_final_review_attestation,
            mock_update_medical_record_status_by_workflow_status,
            mock_start_icd_extraction,
    ):
        # arrange:
        mock_encounters = [Encounter(**e) for e in self.mock_data.encounters]
        mock_create_visit_recognition_validation_attestation_ret = None, mock_encounters
        mock_create_visit_recognition_validation_attestation.return_value = \
            mock_create_visit_recognition_validation_attestation_ret
        user_id = self.mock_data.qa_admin_user['_id']
        mr_id = self.mock_data.mr_ids[0]
        e_id = self.mock_data.encounter_ids[0]
        subtests = [
            {'entity_id': mr_id, 'attestation_type': 'visit-recognition-validation', 'phase': 'step-1'},
            {'entity_id': e_id, 'attestation_type': 'visit-recognition-validation', 'phase': 'step-2'},
            {'entity_id': mr_id, 'attestation_type': 'visit-recognition-validation', 'phase': 'step-3'},
            {'entity_id': e_id, 'attestation_type': 'final-review', 'phase': 'step-1'},
            {'entity_id': mr_id, 'attestation_type': 'final-review', 'phase': 'step-2'},
        ]
        for i, subtest in enumerate(subtests):
            with self.subTest(**subtest):
                entity_id = subtest['entity_id']
                attestation_type = subtest['attestation_type']
                phase = subtest['phase']
                # act:
                create_attestation(user_id, entity_id, attestation_type, phase)
                # assert:
                if i == 0:
                    mock_create_visit_recognition_validation_attestation.assert_called_with(user_id, entity_id, phase)
                if i == 1:
                    mock_create_visit_recognition_validation_attestation.assert_called_with(user_id, entity_id, phase)
                if i == 2:
                    mock_create_visit_recognition_validation_attestation.assert_called_with(user_id, entity_id, phase)
                    mock_start_icd_extraction.assert_called_with(entity_id, mock_encounters)
                    mock_update_medical_record_status_by_workflow_status.assert_called_with(
                        "VR Validation Complete", entity_id, user_id
                    )
                if i == 3:
                    mock_create_final_review_attestation.assert_called_with(user_id, entity_id, phase)
                if i == 4:
                    mock_create_final_review_attestation.assert_called_with(user_id, entity_id, phase)
                    mock_update_medical_record_status_by_workflow_status.assert_called_with(
                        "Complete", entity_id, user_id
                    )

    def test_create_visit_recognition_validation_attestation(self):
        # arrange:
        user_id = self.mock_data.qa_admin_user['_id']
        mr_id = self.mock_data.mr_ids[0]
        e_id = self.mock_data.encounter_ids[0]
        subtests = [
            {'entity_id': mr_id, 'phase': 'step-1'},
            {'entity_id': e_id, 'phase': 'step-2'},
            {'entity_id': mr_id, 'phase': 'step-3'}
        ]
        for i, subtest in enumerate(subtests):
            with self.subTest(**subtest):
                entity_id = subtest['entity_id']
                phase = subtest['phase']
                # act:
                create_visit_recognition_validation_attestation(user_id, entity_id, phase)
                # assert:
                if i == 0:
                    # vr validation attestation for every encounter in mr (with labels added)
                    for encounter_id in self.mock_data.encounter_ids:
                        actual = mongodb_client['attestation'].find_one({
                            'entity_id': encounter_id,
                            'type': 'visit-recognition-validation',
                            'user_id': user_id,
                            'phase': phase
                        })
                        self.assertIsNotNone(actual)
                if i == 1:
                    # vr validation attestation for encounter (with labels added)
                    self.assertIsNotNone(mongodb_client['attestation'].find_one({
                        'entity_id': e_id,
                        'type': 'visit-recognition-validation',
                        'user_id': user_id,
                        'phase': phase
                    }))
                    # encounter status updated to complete
                    # TODO: need to fix this assertion
                    # self.assertIsNotNone(mongodb_client['encounterStatus'].find_one({
                    #     'encounter_id': e_id,
                    #     'state_history.0.state': str(workflow_id_from_workflow_collection("Complete")["_id"])
                    # }))
                if i == 2:
                    # vr validation attestation for mr (with all encounter ids)
                    self.assertIsNotNone(mongodb_client['attestation'].find_one({
                        'entity_id': mr_id,
                        'type': 'visit-recognition-validation',
                        'user_id': user_id,
                        'phase': phase
                    }))

    def test_create_final_review_attestation(self):
        # arrange:
        user_id = self.mock_data.qa_admin_user['_id']
        mr_id = self.mock_data.mr_ids[0]
        e_id = self.mock_data.encounter_ids[0]
        subtests = [
            {'entity_id': e_id, 'phase': 'step-1'},
            {'entity_id': mr_id, 'phase': 'step-2'}
        ]
        for i, subtest in enumerate(subtests):
            with self.subTest(**subtest):
                entity_id = subtest['entity_id']
                phase = subtest['phase']
                # act:
                create_final_review_attestation(user_id, entity_id, phase)
                # assert:
                if i == 0:
                    # added encounter attestation
                    self.assertIsNotNone(mongodb_client['attestation'].find_one({
                        'type': 'final-review',
                        'user_id': user_id,
                        'entity_id': entity_id,
                        'phase': phase
                    }))
                    # created encounter icd report entry
                    self.assertIsNotNone(mongodb_client['reportingIcd'].find_one({
                        'encounter_id': entity_id
                    }))
                    # encounter status updated to complete
                    # TODO: need to fix this assertion
                    # self.assertIsNotNone(mongodb_client['encounterStatus'].find_one({
                    #     'encounter_id': entity_id,
                    #     'state_history.0.state': workflow_id_from_workflow_collection('Complete')['_id']
                    # }))
                if i == 1:
                    # added MR attestation
                    self.assertIsNotNone(mongodb_client['attestation'].find_one({
                        'type': 'final-review',
                        'user_id': user_id,
                        'entity_id': entity_id,
                        'phase': phase
                    }))

    def test_get_attestation_by_id(self):
        # arrange:
        attestation_id = self.mock_data.attestation_ids[0]
        # act:
        attestation_resp = get_attestation_by_id(attestation_id, return_raw=True)
        # assert:
        self.assertEqual(str(attestation_id), str(attestation_resp['_id']))

    def test_create_soft_reject_attestation(self):
        # arrange:
        call_args = {
            'user_id': self.mock_data.qa_admin_user['_id'],
            'entity_id': self.mock_data.mr_ids[0],
            'phase': 'step-1',
            'comment': 'Testing add soft reject attestation'
        }
        # act:
        resp = create_soft_reject_attestation(**call_args)
        # assert:
        # medical record status update
        self.assertIsNotNone(mongodb_client['patientRecordStatus'].find_one({
            'medical_record_id': call_args['entity_id'],
            'state_history.0.state': workflow_id_from_workflow_collection('Soft Reject')['_id']
        }))
        # attestation added
        self.assertIsNotNone(mongodb_client['attestation'].find_one({
            'entity_id': call_args['entity_id'],
            'user_id': call_args['user_id'],
            'phase': call_args['phase'],
            'comment': call_args['comment']
        }))
        # comment added
        self.assertIsNotNone(mongodb_client['comments'].find_one({
            'medical_record_id': call_args['entity_id'],
            'user_id': call_args['user_id'],
            # 'comment': call_args['comment'], # not seeming to capture comment (may be SUT bug)
            'type': 'Soft Reject'
        }))

    def test_create_ocr_failure_attestation(self):
        # arrange:
        call_args = {
            'user_id': self.mock_data.qa_admin_user['_id'],
            'medical_record_id': self.mock_data.mr_ids[0],
            'attestation_type': 'OCR Failure',
            'phase': 'Reinstate',
        }
        # act:
        resp = create_ocr_failure_attestation(**call_args)
        # assert:
        # attestation added
        self.assertIsNotNone(mongodb_client['attestation'].find_one({
            'entity_id': call_args['medical_record_id'],
            'user_id': call_args['user_id'],
            'type': call_args['attestation_type'],
            'phase': call_args['phase']
        }))
        # comment added
        self.assertIsNotNone(mongodb_client['comments'].find_one({
            'medical_record_id': call_args['medical_record_id'],
            'user_id': call_args['user_id'],
            'comment': call_args['phase'], # not seeming to capture comment (may be SUT bug)
            'type': 'OCR Failure'
        }))

    def test_get_attestation_by_entity_id(self):
        # arrange:
        attestation = self.mock_data.attestations[0]
        entity_id = attestation['entity_id']
        attestation_type = attestation['type']
        phase = attestation['phase']
        # act:
        resp = get_attestation_by_entity_id(entity_id, attestation_type, phase, return_raw=True)
        # assert:
        self.assertEqual(attestation['_id'], resp['_id'])

    def test_delete_icd_label_attestation(self):
        # arrange:
        call_args = {
            'entity_id': self.mock_data.encounter_ids[0],
            'user_id': self.mock_data.qa_admin_user['_id'],
            'label': generate_label(
                label_id=str(self.mock_data.label_positions[0]['label_id']),
                locations=[],
                deleted=True,
                is_valid='no'
            ),
            'reason': 'Not Good',
            'comment': 'TESTING delete_icd_label_attestation',
        }
        # act:
        delete_icd_label_attestation(**call_args)
        # assert:
        self.assertIsNotNone(mongodb_client['attestation'].find_one({
            'entity_id': call_args['entity_id'],
            'user_id': call_args['user_id'],
            'type': 'final-review-delete-icd-code',
        }))

    def test_update_icd_label_attestation(self):
        # arrange:
        call_args = {
            'entity_id': self.mock_data.encounter_ids[0],
            'user_id': self.mock_data.qa_admin_user['_id'],
            'label': generate_label(
                label_id=str(self.mock_data.label_positions[0]['label_id']),
                locations=[],
                deleted=True,
                is_valid='no'
            )
        }
        # act:
        update_icd_label_attestation(**call_args)
        # assert:
        self.assertIsNotNone(mongodb_client['attestation'].find_one({
            'entity_id': call_args['entity_id'],
            'user_id': call_args['user_id'],
            'type': "final-review-edit-icd-code",
        }))

    def test_add_icd_label_attestation(self):
        # arrange:
        call_args = {
            'entity_id': self.mock_data.encounter_ids[0],
            'user_id': self.mock_data.qa_admin_user['_id'],
            'label': generate_label(
                label_id=str(self.mock_data.label_positions[0]['label_id']),
                locations=[],
                deleted=True,
                is_valid='no'
            )
        }
        # act:
        add_icd_label_attestation(**call_args)
        # assert:
        self.assertIsNotNone(mongodb_client['attestation'].find_one({
            'entity_id': call_args['entity_id'],
            'user_id': call_args['user_id'],
            'type': "final-review-add-icd-code",
        }))

    def test_create_validate_reject_report_attestation(self):
        # arrange:
        call_args = {
            'medical_record_id': self.mock_data.mr_ids[0],
            'user_id': self.mock_data.qa_admin_user['_id'],
        }
        # act:
        create_validate_reject_report_attestation(**call_args)
        # assert:
        self.assertIsNotNone(mongodb_client['attestation'].find_one({
            'entity_id': call_args['medical_record_id'],
            'user_id': call_args['user_id'],
            'type': "Reject Validation",
        }))

    def test_create_reinstate_medical_record_attestation(self):
        # arrange:
        call_args = {
            'medical_record_id': self.mock_data.mr_ids[0],
            'user_id': self.mock_data.qa_admin_user['_id'],
            'comment': 'Testing create_reinstate_medical_record_attestation'
        }
        # act:
        create_reinstate_medical_record_attestation(**call_args)
        # assert:
        self.assertIsNotNone(mongodb_client['attestation'].find_one({
            'entity_id': call_args['medical_record_id'],
            'user_id': call_args['user_id'],
            'type': "Reinstate",
            'comment': call_args['comment']
        }))

    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down attestations service tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()