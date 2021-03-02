import unittest
import mongomock
from unittest.mock import patch
from logger import BaseLogger
from dataclasses import dataclass
# system under test imports
from v2.batch_status.models import (
    get_batch_status_doa_by_id,
    get_batch_status_doa_by_batch_id)
from v2.batch_status import constants as const

#services
mock_db = mongomock.MongoClient().db
not_db = {}
mock_logger = BaseLogger("Workflow - BatchStatus V2")

# mock dataclass
@dataclass
class MockDataClass:
    value: str

@patch('v2.batch_status.models.db',mock_db)
@patch('v2.batch_status.models.batch_status_v2_logger',mock_logger)
class TestBatchStatusModels(unittest.TestCase):
    """
    Unit tests for the batch status models.py file
    Provides mocked services for mongodb and logger
    """

    def setUp(self):
        self.log = BaseLogger("Testing")
        self.log.info("setting up batch status service tests")
        self.empty_test_id = "123456789012345678901233"
        # setup mock db for tests
        self.batch_id = mock_db[const.BATCH_STATUS].insert_one({"TESTING": True}).inserted_id
        self.batch_status_id = mock_db[const.BATCH_STATUS_COLLECTION].insert_one({const.BATCH_ID: self.batch_id}).inserted_id


    @patch('v2.batch_status.models.get_current_batch_status', return_value="failed")
    def test_get_batch_status_doa_by_batch_id_doesnt_call_get_current_batch_status_when_batch_id_invalid(
            self,
            mock_get_current_batch_status):
        """
        testing get_get_batch_status_by_batch_id doesn't call get current batch when we have invalid
        batch id; mocked with get_current_batch_status
        """
        ret = get_batch_status_doa_by_batch_id(self.empty_test_id)
        mock_get_current_batch_status.assert_not_called()
        self.assertIsNone(ret)


    @patch('v2.batch_status.models.get_current_batch_status',return_value="success")
    def test_get_batch_status_doa_by_batch_id_calls_get_current_batch_status_when_batch_id_valid(
            self,
            mock_get_current_batch_status):
        """
        testing that get_batch_status_doa_by_batch_id calls get current batch status when batch_id valid
        """
        mock_get_current_batch_status.return_value = "testing"
        ret = get_batch_status_doa_by_batch_id(self.batch_id)
        self.assertEqual(ret, "testing")
        mock_get_current_batch_status.assert_called()


    @patch('v2.batch_status.models.db', not_db)
    def test_get_batch_status_doa_by_batch_id_with_db_failure_returns_null(self):
        """
        tests get_batch_status_doa_by_batch_id with db error returns null
        """
        ret = get_batch_status_doa_by_batch_id(self.batch_id)
        self.assertIsNone(ret)


    @patch('v2.batch_status.models.generate_batch_status_dao')
    def test_get_batch_status_doa_by_id_returns_value_sad(self,mock_generate_batch_status_dao):
        """
        tests get_batch_status_doa_by_id with empty test id does not call generate_batch_status_dao
        """
        ret = get_batch_status_doa_by_id(self.empty_test_id)
        self.assertIsNone(ret)
        mock_generate_batch_status_dao.assert_not_called()


    @patch('v2.batch_status.models.generate_batch_status_dao',return_value=MockDataClass("happy"))
    def test_get_batch_status_doa_by_id_returns_value_happy(self,mock_generate_batch_status_dao):
        """
        test get_batch_status_doa_by_id returns expected value when we supply valid batch_status_id
        """
        ret = get_batch_status_doa_by_id(self.batch_status_id)
        self.assertEqual(ret,{"value":"happy"})


    @patch('v2.batch_status.models.db', not_db)
    def test_get_batch_status_doa_by_id_with_db_failure_returns_null(self):
        """
        test get_batch_status_doa_by_id returns null when there is a DB exception raised
        """
        ret = get_batch_status_doa_by_id(self.batch_status_id)
        self.assertIsNone(ret)


    def tearDown(self):
        self.log.info("tearing down batch status service tests")


if __name__ == '__main__':
    unittest.main()