import unittest
from datetime import datetime

from bson import ObjectId

from logger import BaseLogger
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
    random_data_gen as rgen
)
sut_config = Config()
import constants as sut_const
import v2.medical_record.constants as mut_const
from v2.medical_record.models import (
    generate_medical_record_dao,
    update_medical_record_dao,
    is_valid_medical_record_id, MedicalRecord,
)


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('v2.medical_record.models.db',mongodb_client)
class TestMedicalRecordModels(unittest.TestCase):

    log = BaseLogger("Medical Record Models Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up medical record models tests")
        cls.mock_data = setupMockData(mongodb_client,True)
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


    @patch('v2.medical_record.models.generate_medical_record_dao')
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



if __name__ == '__main__':
    unittest.main()