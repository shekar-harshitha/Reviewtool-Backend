import unittest
from dataclasses import asdict
from datetime import datetime

from bson import ObjectId

from unittest.mock import patch, Mock, call, MagicMock

from app.attestation.constants import REINSTATE_TYPE
from app.encounter.service import Encounter
from app.medical_record_status.service import StateHistory
from app.workflow.models import workflow_id_from_workflow_collection
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
# system under test imports
from config import Config
sut_config = Config()
import constants as sut_const
import app.medical_record.constants as mut_const
from app.medical_record.service import (
    generate_medical_record,
    MedicalRecord, create_medical_record, get_medical_record_by_id, get_medical_records_for_workflow,
    get_medical_records_assigned_to_user, update_medical_record_by_id, get_medical_records_by_batch_id_with_status,
    create_presigned_url, get_medical_record_pdf, start_icd_extraction, update_fields_on_medical_record,
    reinstate_medical_record, reprocess_medical_record,
)
from test.test_helper import (
    random_data_gen as rgen, set_logger
)
from manage import microservice_db as mongodb_client

class TestMedicalRecordService(unittest.TestCase):

    log = set_logger("Medical Record Service Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up medical record service tests")
        cls.mock_data = setupMockData(mongodb_client)
        cls.gen_medical_record_args = lambda x: {
            '_id':-1,
            'file_name': rgen(str),
            'medical_record_name':None,
            's3_url':rgen(str),
            'batch_id':rgen(str),
            'comment':rgen(str),
            'record_content':[],
            'total_pages':rgen(int),
            'priority':'high',
            'reject':False,
            'error':rgen(dict),
            'confidence_score':.123,
            'state_id':rgen(str),
            'date_assigned': datetime.strptime('20210312', '%Y%m%d'),
            'assigned_id':rgen(str),
            'year':rgen(str),
            'plan':rgen(str),
            'type':rgen(str),
            'time_stamp': datetime.strptime('20210312','%Y%m%d')
        }

    @patch('app.medical_record.service.validate_list_of_record_content_id')
    def test_mr_add_record_content_ids(self,mock_validate_list_of_record_content_id):
        # arrange
        call_args = {'record_content':[rgen(dict) for _ in range(4)]}
        stub_mr_contents = [rgen(dict) for _ in range(4)]
        mock_validate_list_of_record_content_id.return_value = stub_mr_contents
        mr_args = self.gen_medical_record_args()
        mr_args['record_content'] = []
        medical_record = MedicalRecord(**mr_args)
        # act
        medical_record.add_record_content_ids(**call_args)
        # assert
        mock_validate_list_of_record_content_id.assert_called_with(call_args['record_content'])
        for i, expected in enumerate(stub_mr_contents):
            self.assertEqual(expected,medical_record.record_content[i])

    @patch('app.medical_record.service.get_medical_record_batch_meta_data_by_medical_record')
    def test_mr_get_batch_meta(self,mock_get_medical_record_batch_meta_data_by_medical_record):
        mock_year = rgen(int)
        mock_plan = rgen(str)
        mock_type = rgen(str)
        mock_get_medical_record_batch_meta_data_by_medical_record.return_value = (mock_year,mock_plan,mock_type)
        medical_record = MedicalRecord(**self.gen_medical_record_args())
        # act
        medical_record = medical_record.get_batch_meta()
        # assert
        year = medical_record.year
        plan = medical_record.plan
        type = medical_record.type
        mock_get_medical_record_batch_meta_data_by_medical_record.assert_called_with(medical_record)
        self.assertEqual(mock_year,year)
        self.assertEqual(mock_plan,plan)
        self.assertEqual(mock_type,type)

    def test_create_medical_record(self):
        # arrange:
        call_args = {
            'file_name': rgen(str),
            's3_url': rgen(str),
            'batch_id': self.mock_data.batch_id,
            'total_pages': rgen(int)
        }
        # act:
        mr_resp = create_medical_record(**call_args)
        # assert:
        self.assertIsNotNone(mongodb_client['patients'].find_one({
            'batch_id': call_args['batch_id'], 'file_name': call_args['file_name']
        }))
        self.assertIsNotNone(mongodb_client['patientRecordStatus'].find_one({
            'medical_record_id': mr_resp['_id']
        }))
        self.assertIn(mr_resp['_id'], mongodb_client['batches'].find_one({
            '_id': call_args['batch_id']
        })['medical_records'])

    def test_get_medical_record_by_id(self):
        # arrange:
        mr_id = str(self.mock_data.mr_ids[0])
        # act:
        res_mr = get_medical_record_by_id(medical_record_id=mr_id, return_raw=True, get_batch_meta=True)
        # assert:
        self.assertEqual(ObjectId(mr_id), res_mr['_id'])
        self.assertIsNotNone(res_mr['year'])
        self.assertIsNotNone(res_mr['plan'])
        self.assertIsNotNone(res_mr['type'])

    def test_get_medical_records_for_workflow(self):
        # arrange:
        user_id = str(self.mock_data.qa_admin_user['_id'])
        mr = self.mock_data.mrs[0]
        mr_name = mr['medical_record_name']
        mongodb_client['patients'].update_one(
            {'medical_record_name': mr_name, 'batch_id': mr['batch_id']},
            {'$set': {'assigned_id': ObjectId(user_id)}}
        )
        status = 'New'
        # act:
        mrs_resp, _ = get_medical_records_for_workflow(user_id=user_id, status=status)
        # assert:
        self.assertListEqual([mr['_id']], [m['_id'] for m in mrs_resp])

    def test_get_medical_records_assigned_to_user(self):
        # arrange:
        user_id = str(self.mock_data.qa_admin_user['_id'])
        mr = self.mock_data.mrs[0]
        mr_name = mr['medical_record_name']
        mongodb_client['patients'].update_one(
            {'medical_record_name': mr_name, 'batch_id': mr['batch_id']},
            {'$set': {'assigned_id': ObjectId(user_id)}}
        )
        # act:
        mrs_resp, _ = get_medical_records_assigned_to_user(user_id=user_id)
        # assert:
        self.assertListEqual([mr['_id']], [m['_id'] for m in mrs_resp])

    @unittest.skip('FLAKY')
    def test_update_medical_record_by_id(self):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        mr_id = self.mock_data.mr_ids[0]
        priority = 'critical'
        reject = True
        error = {'rationale': 'Bad Record'}
        # act:
        resp_mr = update_medical_record_by_id(
            medical_record_id=mr_id,
            priority=priority,
            reject=reject,
            error=error
        )
        # assert:
        updated_mr = mongodb_client['patients'].find_one({'_id': mr_id})
        self.assertEqual(priority, updated_mr['priority'])
        self.assertEqual(error, updated_mr['error'])
        self.assertEqual(reject, updated_mr['reject'])
        updated_mr_status = mongodb_client['patientRecordStatus'].find_one({'medical_record_id': mr_id})
        self.assertEqual(
            mongodb_client['workflows'].find_one({'label': 'Rejected'})['_id'],
            updated_mr_status['state_history'][0]['state']
        )

    def test_get_medical_records_by_batch_id_with_status(self):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        batch_id = str(self.mock_data.batch_id)
        # act:
        mrs_resp, _ = get_medical_records_by_batch_id_with_status(batch_id)
        # assert:
        expected_mr_ids = sorted(self.mock_data.mr_ids)
        actual_mr_ids = sorted([m._id for m in mrs_resp])
        self.assertListEqual(expected_mr_ids, actual_mr_ids)

    @patch('app.medical_record.service.get_s3_client')
    def test_create_presigned_url(self, mock_get_s3_client):
        # arrange:
        bucket_name = sut_config.AWS_ENVIRONMENT_BUCKET
        object_name = 'test.txt'
        mock_s3_client = MagicMock()
        mock_get_s3_client.return_value = mock_s3_client
        mock_s3_client.generate_presigned_url.return_value = 3
        # act:
        resp = create_presigned_url(bucket_name=bucket_name, object_name=object_name)
        # assert:
        mock_s3_client.assert_has_calls([
            call.generate_presigned_url(
                'get_object',
                Params={'Bucket': bucket_name, 'Key': object_name},
                ExpiresIn=sut_config.S3_SIGNED_URL_EXPIRATION
            )
        ])
        self.assertEqual(3, resp)

    @patch('app.medical_record.service.get_bucket_and_key')
    @patch('app.medical_record.service.create_presigned_url')
    def test_get_medical_record_pdf(self, mock_create_presigned_url, mock_get_bucket_and_key):
        # arrange:
        mr = self.mock_data.mrs[0]
        mr_id = mr['_id']
        mr_s3_url = mr['s3_url']
        mock_s3_bucket = rgen(str)
        mock_s3_key = rgen(str)
        mock_get_bucket_and_key.return_value = mock_s3_bucket, mock_s3_key, None
        mock_presigned_url = 'fake_url'
        mock_create_presigned_url.return_value = mock_presigned_url
        # act:
        resp = get_medical_record_pdf(mr_id)
        # assert:
        mock_get_bucket_and_key.assert_called_once_with(mr_s3_url)
        mock_create_presigned_url.assert_called_once_with(mock_s3_bucket, mock_s3_key)
        self.assertEqual(mock_presigned_url, resp)

    @patch('app.medical_record.service.invoke_microservice_method_using_binding')
    def test_start_icd_extraction(self, mock_invoke_microservice_method_using_binding):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        mr_id = str(self.mock_data.mr_ids[0])
        for subtest in [
            {'encounters': [], 'invoked': False},
            {'encounters': [Encounter(**e) for e in self.mock_data.encounters], 'invoked': True}
        ]:
            with self.subTest(**subtest):
                encounters = subtest['encounters']
                invoked = subtest['invoked']
                # act:
                start_icd_extraction(medical_record_id=mr_id, encounters=encounters)
                # assert:
                if invoked:
                    mock_invoke_microservice_method_using_binding.assert_called()
                else:
                    mock_invoke_microservice_method_using_binding.assert_not_called()

    def test_update_fields_on_medical_record(self):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        mr_id = str(self.mock_data.mr_ids[0])
        state_history = StateHistory(
            state=str(mongodb_client['workflows'].find_one({'label': 'Submitted'})['_id']),
            assignee=str(self.mock_data.qa_coder_user['_id'])
        )
        # act:
        update_fields_on_medical_record(mr_id, state_history)
        # assert:
        updated_mr = mongodb_client['patients'].find_one({'_id': ObjectId(mr_id)})
        self.assertEqual(ObjectId(state_history.state), updated_mr['state_id'])
        self.assertEqual(ObjectId(state_history.assignee), updated_mr['assigned_id'])

    def test_reinstate_medical_record(self):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        mr_id = str(self.mock_data.mr_ids[0])
        user_id = str(self.mock_data.qa_coder_user['_id'])
        comment = 'Testing Reinstate Medical Record'
        assigned_to_id = str(self.mock_data.qa_coder_user['_id'])
        # act:
        reinstate_medical_record(
            medical_record_id=mr_id,
            user_id=user_id,
            comment=comment,
            assigned_to_id=assigned_to_id
        )
        # assert:
        # deleted reject reports
        self.assertIsNone(mongodb_client['reportingReject'].find_one({'medical_record_id': ObjectId(mr_id)}))
        # new attestation
        self.assertIsNotNone(mongodb_client['attestation'].find_one(
            {
                'entity_id': ObjectId(mr_id),
                'user_id': ObjectId(user_id),
                'assigned_to_id': ObjectId(assigned_to_id),
                'comment': comment,
            }
        ))
        # updated mr status
        self.assertIsNotNone(mongodb_client['patientRecordStatus'].find_one(
            {
                'state_history.0.state': workflow_id_from_workflow_collection("Waiting for VR Validation")["_id"],
                'medical_record_id': ObjectId(mr_id),
                'state_history.0.assignee': ObjectId(assigned_to_id)
             }
        ))
        # new comment
        self.assertIsNotNone(mongodb_client['comments'].find_one(
            {
                'user_id': ObjectId(user_id),
                'medical_record_id': ObjectId(mr_id),
                'comment': comment,
                'type': REINSTATE_TYPE
             }
        ))

    @patch('app.medical_record.service.invoke_ocr_microservice_to_reprocess_medical_record')
    def test_reprocess_medical_record(self, mock_invoke_ocr_microservice_to_reprocess_medical_record):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        mr_id = str(self.mock_data.mr_ids[0])
        user_id = str(self.mock_data.qa_coder_user['_id'])
        # create ocr failure attestation
        mongodb_client['attestation'].insert_one({
            "user_id": None,
            "phase": "Failed",
            "type": "OCR Failure",
            "labels": [],
            "encounter_ids": [],
            "comment": "",
            "reason": "",
            "details": {
                "page_number": 0,
                "reason": "it just failed"
            },
            "entity_id":ObjectId(mr_id),
        })
        # act:
        reprocess_medical_record(mr_id, user_id)
        # assert:
        # ocr reprocess attestation added
        self.assertIsNotNone(mongodb_client['attestation'].find_one({
                'entity_id': ObjectId(mr_id),
                'type': 'OCR Failure',
                'phase': 'Reprocess',
                'user_id': ObjectId(user_id)
        }))
        # new mr status of ocr in progress
        self.assertIsNotNone(mongodb_client['patientRecordStatus'].find_one({
            'medical_record_id': ObjectId(mr_id),
            'state_history.0.state': workflow_id_from_workflow_collection("OCR in Progress")["_id"],
        }))
        # TODO: assert on invalidate_collection_data_by_medical_record_id
        # invoke_ocr_microservice_to_reprocess_medical_record called
        mock_invoke_ocr_microservice_to_reprocess_medical_record.assert_called_once_with(
            get_medical_record_by_id(mr_id, return_raw=True), 0
        )

    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down medical record service tests")
        tearDownMockData(mongodb_client)


if __name__ == '__main__':
    unittest.main()