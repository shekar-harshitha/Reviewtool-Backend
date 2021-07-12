import unittest
from bson import ObjectId
from datetime import datetime
import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
import mongomock
# system under test imports
from config import Config
from test.test_helper import (
    random_data_gen as rgen, set_logger
)
sut_config = Config()
import constants as sut_const
import app.medical_record.constants as mut_const
from app.medical_record.models import (
    generate_medical_record_dao,
    update_medical_record_dao,
    is_valid_medical_record_id, MedicalRecord, add_medical_record, get_medical_record_doa_by_id,
    get_medical_record_assigned_to_user_daos, get_medical_records_by_batch_id,
    get_medical_records_without_output_reports, get_medical_records_by_status,
)


from manage import microservice_db as mongodb_client


class TestMedicalRecordModels(unittest.TestCase):

    log = set_logger("Medical Record Models Tests")

    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up medical record models tests")
        cls.mock_data = setupMockData(mongodb_client)
        cls.mock_medical_record = MedicalRecord(
            _id=cls.mock_data.mr_ids[0],
            medical_record_name=rgen(str),
            file_name=rgen(str),
            s3_url=rgen(str),
            batch_id=cls.mock_data.batch_id,
            record_content=[],
            comment=rgen(str),
            priority=rgen(str),
            reject=False,
            error={},
            confidence_score=.99,
            state_id=None,
            assigned_id=None,
            time_stamp=datetime.strptime('20210312','%Y%m%d')
        )

    def test_add_medical_record(self):
        # arrange:
        call_args = {
            'file_name': rgen(str),
            's3_url': rgen(str),
            'batch_id': ObjectId(),
            'medical_record_name': rgen(str),
            'total_pages': rgen(int)
        }
        # act:
        resp_id = add_medical_record(**call_args)
        # assert:
        self.assertIsNotNone(mongodb_client['patients'].find_one(call_args))

    def test_get_medical_record_dao_by_id(self):
        # arrange:
        mr = mongodb_client['patients'].find_one({'_id': self.mock_data.mr_ids[0]})
        mr_id = str(mr['_id'])
        # act:
        actual_mr = get_medical_record_doa_by_id(mr_id)
        # assert:
        self.maxDiff = None
        # drop record content
        del mr['record_content']
        del actual_mr['record_content']
        del actual_mr['date_assigned']
        self.assertDictEqual(mr, actual_mr)

    def test_get_medical_record_assigned_to_user_daos(self):
        # arrange:
        user_id = str(self.mock_data.qa_admin_user['_id'])
        mr = self.mock_data.mrs[0]
        mr_name = mr['medical_record_name']
        mongodb_client['patients'].update_one(
            {'batch_id': self.mock_data.batch_id, 'medical_record_name': mr_name},
            {'$set': {'assigned_id': ObjectId(user_id)}}
        )
        search = {'query_field': 'medical_record_name', 'query': mr_name}
        # act:
        mrs_resp, pagination_resp = get_medical_record_assigned_to_user_daos(user_id, query=search)
        # assert:
        self.assertEqual(mr['_id'], mrs_resp[0]['_id'])

    def test_get_medical_records_by_batch_id(self):
        # arrange:
        batch_id = str(self.mock_data.batch_id)
        pagination = {
            'order_by': 'medical_record_name',
            'order': 'asc',
            'off_set': 10,
            'page': 1,
        }
        # act:
        mrs_resp, pagination_resp = get_medical_records_by_batch_id(batch_id, pagination=pagination)
        # assert:
        expected_sorted_mr_ids = [m['_id'] for m in sorted(self.mock_data.mrs, key=lambda m: m['medical_record_name'])]
        actual_sorted_mr_ids = [m['_id'] for m in mrs_resp]
        self.assertListEqual(expected_sorted_mr_ids, actual_sorted_mr_ids)

    def test_get_medical_records_without_output_reports(self):
        # arrange:
        batch_id = self.mock_data.batch_id
        # act:
        mrs_without_reports = get_medical_records_without_output_reports(batch_id=batch_id)
        # assert:
        # NOTE: closely tied to the test data
        expected_mrs_without_reports = self.mock_data.mr_ids[1:]
        actual_mrs_without_reports = [m['_id'] for m in mrs_without_reports]
        self.assertListEqual(expected_mrs_without_reports, actual_mrs_without_reports)

    def test_get_medical_records_by_status(self):
        # arrange:
        batch_id = self.mock_data.batch_id
        # act:
        mrs_by_status_resp = get_medical_records_by_status(batch_id=batch_id)
        # assert:
        # NOTE: closely tied to the test data
        # NOTE: query does not work properly with mongomock
        expected_results = {
            'New': [mongodb_client['patients'].find_one({'_id': self.mock_data.mr_ids[0]})],
            'OCR in Progress': [mongodb_client['patients'].find_one({'_id': self.mock_data.mr_ids[1]})]
        }
        self.assertDictEqual(expected_results, mrs_by_status_resp)

    def test_is_valid_medical_record_id(self,):
        # arrange
        for medical_record_id, expected_result, raises in [
            # MEDICAL_RECORD_ID, EXPECTED_RESULT, RAISES
            ('', False,True),
            (ObjectId(), False,False),
            (self.mock_data.mr_ids[0],True,False)
        ]:
            with self.subTest(medical_record_id=medical_record_id,expected_result=expected_result,raises=raises):
                if raises:
                    # act and assert
                    with self.assertRaises(Exception) as cm:
                        is_valid_medical_record_id(medical_record_id,False)
                else:
                    # act
                    actual_result = is_valid_medical_record_id(medical_record_id,False)
                    # assert
                    self.assertEqual(expected_result,actual_result)


    @patch('app.medical_record.models.generate_medical_record_dao')
    def test_update_medical_record_dao(self,mock_generate_medical_record_dao):
        # arrange
        self.maxDiff=None
        mock_medical_record = self.mock_medical_record
        mock_generate_medical_record_dao.return_value = mock_medical_record
        # act
        result = update_medical_record_dao({'_id':str(ObjectId())})
        # assert
        expected = mock_medical_record.as_dao_dic()
        actual = mongodb_client[mut_const.MEDICAL_RECORD_COLLECTION].find_one({'_id':ObjectId(result)})
        self.assertDictEqual(expected,actual)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down medical record models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()