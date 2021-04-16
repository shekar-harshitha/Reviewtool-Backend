import unittest
from dataclasses import asdict
from datetime import datetime
import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock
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
    MedicalRecord,
)
from test.test_helper import (
    random_data_gen as rgen, set_logger
)

class TestMedicalRecordService(unittest.TestCase):

    log = set_logger("Medical Record Service Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up medical record service tests")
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


    def test_create_medical_record(self):
        # arrange
        call_args = self.gen_medical_record_args()
        # act
        mr = MedicalRecord(**call_args)
        # assert
        self.assertDictEqual(call_args,asdict(mr))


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




    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down medical record service tests")


if __name__ == '__main__':
    unittest.main()