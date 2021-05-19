import unittest
from datetime import datetime, timezone
import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock

from app.medical_record.models import get_medical_records_without_output_reports, get_medical_records_by_status
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
import mongomock
# system under test imports
from config import Config
sut_config = Config()
import constants as sut_const
import app.batch.constants as mut_const
from app.batch.models import (
    generate_batch,
    BatchDAO,
    add_batch,
)
from test.test_helper import (
    random_data_gen as rgen, set_logger,
)
from dataclasses import dataclass, asdict
from manage import microservice_db


#service fakes
mongodb_client = microservice_db  #mongomock.MongoClient().db


@patch('app.batch.models.db',mongodb_client)
class TestBatchModels(unittest.TestCase):

    log = set_logger("Batch Models Tests")


    @classmethod
    def setUpClass(cls):
        """
        Setting up the following:
            - encounter model objects such as LabelDAO, PositionDAO ect.
        """
        cls.log.info("setting up batch models tests")
        cls.get_batch_args = lambda: {
            'year':rgen(int),
            'plan': rgen(str),
            'provider':rgen(str),
            'customer':rgen(str),
            'priority':rgen(str),
            'batch_name':rgen(str),
            '_id':1,
            'type':rgen(str),
            'metadata':{},
            'medical_records':[]
        }


    @patch('app.batch.models.BatchDAO')
    def test_generate_batch(self, mock_BatchDAO):
        # arrange
        gen_args = lambda: {
            'year':rgen(int),
            'plan': rgen(str),
            'provider':rgen(str),
            'customer':rgen(str),
            'priority':rgen(str),
            'batch_name':rgen(str),
            '_id':1,
            'type':rgen(str),
            'metadata':{},
            'medical_records':[],
            'time_stamp': datetime.now(tz=timezone.utc)
        }
        call_args = gen_args()
        mock_args = gen_args()
        mock_return_dao = BatchDAO(**mock_args)
        mock_BatchDAO.return_value = mock_return_dao
        # act
        actual = generate_batch(**call_args)
        # assert
        mock_BatchDAO.assert_called_with(**call_args)
        self.assertDictEqual(asdict(mock_return_dao),asdict(actual))


    @patch('app.batch.models.generate_batch')
    def test_add_batch(self, mock_generate_batch):
        # arrange
        gen_args = lambda: {
            'year': rgen(int),
            'plan': rgen(str),
            'provider': rgen(str),
            'customer': rgen(str),
            'priority': rgen(str),
            'batch_name': rgen(str),
            'type': rgen(str),
        }
        call_args = gen_args()
        mock_batch = BatchDAO(**gen_args())
        mock_generate_batch.return_value = mock_batch
        # act
        result = add_batch(**call_args)
        # assert
        db_item = mongodb_client[mut_const.BATCHES_COLLECTION].find_one({'batch_name':mock_batch.batch_name})
        self.assertEqual(str(db_item['_id']),result)


    def test_get_medical_records_without_output_reports(self):
        # arrange
        batch_id = '606b8feeead39097a5255cfd'
        # act
        result = get_medical_records_without_output_reports(batch_id=batch_id)
        # assert
        self.assertIsNotNone(result)

    def test_get_medical_records_by_status(self):
        # arrange
        batch_id = '606b8feeead39097a5255cfd'
        # act
        result = get_medical_records_by_status(batch_id=batch_id)
        # assert
        self.assertIsNotNone(result)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down batch models tests")



if __name__ == '__main__':
    unittest.main()