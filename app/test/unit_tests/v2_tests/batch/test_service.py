import unittest
from dataclasses import asdict

from logger import BaseLogger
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
import v2.batch.constants as mut_const
from v2.batch.service import (
    get_current_status,
    update_batch_status_for_completed_medical_records,
    schedule_job_to_update_batch_status_for_completed_medical_records,
    Batch, get_batches_for_report,
)
from apscheduler.schedulers.background import BackgroundScheduler
import mongomock
from test.test_helper import (
    random_data_gen as rgen,
)



#service fakes
mongodb_client = mongomock.MongoClient().db


class TestBatchService(unittest.TestCase):

    log = BaseLogger("Batch Service Tests")


    @classmethod
    def setUpClass(cls):
        """
        Setting up the following:
            - mock data into mock database
            - encounter model objects such as LabelDAO, PositionDAO ect.
        """
        cls.log.info("setting up batch service tests")
        cls.mock_data = setupMockData(mongodb_client,True)
        cls.mock_batch = Batch(
            year=rgen(int),
            plan=rgen(str),
            provider=rgen(str),
            customer=rgen(str),
            priority=rgen(str),
            batch_name=rgen(str),
            state_id=rgen(str),
            _id=rgen(str),
            type=rgen(str),
            medical_records=[],
            total_charts=rgen(int),
            total_pages=rgen(int),
            metadata=rgen(dict)
        )


    @patch('v2.batch.service.passthrough')
    def test_update_batch_status_for_completed_medical_records(self,mock_passthrough):
        # arrange
        mock_workflow_id_from_workflow_collection = MagicMock()
        mock_add_or_update_batch_status = MagicMock()
        mock_get_batches_for_newly_completed_medical_records = MagicMock()
        mock_passthrough.return_value = (
            mock_workflow_id_from_workflow_collection,
            mock_add_or_update_batch_status,
            mock_get_batches_for_newly_completed_medical_records
        )
        stub_returns = {
            'mock_workflow_id_from_workflow_collection': {'_id':'mock workflow'},
            'mock_get_batches_for_newly_completed_medical_records': [
                {'_id':'mock batch1'},
                {'_id':'mock batch2'},
                {'_id':'mock batch3'},
            ]
        }
        mock_workflow_id_from_workflow_collection.return_value = \
            stub_returns['mock_workflow_id_from_workflow_collection']
        mock_get_batches_for_newly_completed_medical_records.return_value = \
            stub_returns['mock_get_batches_for_newly_completed_medical_records']
        # act
        update_batch_status_for_completed_medical_records()
        # assert
        mock_workflow_id_from_workflow_collection.assert_has_calls([call('Complete'),call('Rejected')])
        mock_get_batches_for_newly_completed_medical_records.assert_called_once_with(
            stub_returns['mock_workflow_id_from_workflow_collection']
            ['_id'],stub_returns['mock_workflow_id_from_workflow_collection']['_id']
        )
        mock_add_or_update_batch_status.assert_has_calls([
            call(stub_returns['mock_workflow_id_from_workflow_collection']['_id'],str(batch['_id']))
            for batch in stub_returns['mock_get_batches_for_newly_completed_medical_records']])


    @patch('v2.batch.service.passthrough')
    def test_schedule_job_to_update_batch_status_for_completed_medical_records(self, mock_passthrough):
        # arrange
        mock_BackgroundScheduler = MagicMock(BackgroundScheduler)
        mock_passthrough.return_value = (mock_BackgroundScheduler)
        mock_BackgroundScheduler_object = MagicMock(BackgroundScheduler)
        mock_BackgroundScheduler.return_value = mock_BackgroundScheduler_object
        # act
        schedule_job_to_update_batch_status_for_completed_medical_records()
        # assert
        mock_BackgroundScheduler_object.add_job.assert_called_once_with(
            update_batch_status_for_completed_medical_records,'interval',minutes=60
        )
        mock_BackgroundScheduler_object.start.assert_called_once()


    @parameterized.expand(['output','reject'])
    @patch('v2.batch.service.generate_batch')
    @patch('v2.batch.service.get_batches_by_batch_status_ids')
    @patch('v2.batch.service.passthrough')
    def test_get_batches_for_report(self,
            report_type, mock_passthrough,mock_get_batches_by_batch_status_ids,mock_generate_batch):
        # arrange
        mock_workflow_id_from_workflow_collection = MagicMock()
        mock_passthrough.return_value = mock_workflow_id_from_workflow_collection
        def workflow_id_side_effect_fn(*args):
            workflow_type = args[0]
            return {'_id':workflow_type}
        stub_returns = {
            'mock_workflow_id_from_workflow_collection': workflow_id_side_effect_fn,
            'mock_get_batches_by_batch_status_ids': [self.mock_data.batch],
            'mock_generate_batch': self.mock_batch
        }
        mock_workflow_id_from_workflow_collection.side_effect = \
            stub_returns['mock_workflow_id_from_workflow_collection']
        mock_get_batches_by_batch_status_ids.return_value = \
            stub_returns['mock_get_batches_by_batch_status_ids']
        mock_generate_batch.return_value = stub_returns['mock_generate_batch']
        # act
        result = get_batches_for_report(report_type)
        # assert
        mock_workflow_id_from_workflow_collection.assert_has_calls([
            call('Complete'),call('In Progress')
        ])
        if report_type == 'output':
            mock_get_batches_by_batch_status_ids.assert_called_once_with(['Complete'])
        elif report_type == 'reject':
            mock_get_batches_by_batch_status_ids.assert_called_once_with(['Complete','In Progress'])
        mock_generate_batch.assert_has_calls([
            call(**b) for b in stub_returns['mock_get_batches_by_batch_status_ids']
        ])
        expected = [
            asdict(stub_returns['mock_generate_batch'])
            for _ in range(len(stub_returns['mock_get_batches_by_batch_status_ids']))
        ]
        for i, e in enumerate(expected):
            self.assertDictEqual(e,result[i])


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down batch service tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()