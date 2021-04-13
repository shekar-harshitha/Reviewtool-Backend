import unittest

import mongomock

import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock

from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
# system under test imports
from config import Config
from test.test_helper import set_logger

sut_config = Config()
import constants as sut_const
import app.batch_status.constants as mut_const
from app.batch_status.service import (
    generate_batch_state_history, get_batch_statuses_by_workflow_id,
)
from manage import microservice_db as mongo_client


class TestBatchStatusService(unittest.TestCase):

    log = set_logger("Batch Status Service Tests")
    mock_data = None


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up batch status service tests")
        cls.mock_data = setupMockData(mongo_client)


    def test_get_batch_statuses_by_workflow_id(self):
        """
        Arrange: getting the latest batch status for our mock data for our expected value
        Act: call get_batches_by_status with status of our mock data batch status
        Assert: we expect our mock data batch to be in the set of batches returned for this status
        """
        # Arrange:
        batch_status = mongo_client['batchStatus'].find_one({'_id': self.mock_data.batch_status_id})
        workflow_id = batch_status['state_history'][0]['state']
        # Act:
        batches = get_batch_statuses_by_workflow_id(workflow_id, return_raw=True)
        # Assert:
        batch = list(filter(lambda b: b['batch_id'] == self.mock_data.batch_id, batches))
        self.assertEqual(1, len(batch))


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down batch status service tests")
        tearDownMockData(mongo_client)



if __name__ == '__main__':
    unittest.main()