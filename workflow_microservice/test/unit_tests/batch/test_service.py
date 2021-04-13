import unittest
from dataclasses import asdict
from datetime import datetime, timedelta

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
import app.batch.constants as mut_const
from app.batch.service import (
    get_current_status,
    update_batch_status_for_completed_medical_records,
    schedule_job_to_update_batch_status_for_completed_medical_records,
    Batch, get_batches_for_report, move_batch_data_to_history_for_submitted_batches,
)
from apscheduler.schedulers.background import BackgroundScheduler
import mongomock
from test.test_helper import (
    random_data_gen as rgen, set_logger,
)



class TestBatchService(unittest.TestCase):

    log = set_logger("Batch Service Tests")
    mock_data = None
    mongodb_client = None


    @classmethod
    def setUpClass(cls):
        """
        Setting up the following:
            - mock data into mock database
            - encounter model objects such as LabelDAO, PositionDAO ect.
        """
        from manage import microservice_db as mongodb_client
        cls.mongodb_client = mongodb_client
        cls.log.info("setting up batch service tests")
        cls.mock_data = setupMockData(cls.mongodb_client)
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


    @patch('app.batch.service.passthrough')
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


    @patch('app.batch.service.passthrough')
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
    @patch('app.batch.service.generate_batch')
    @patch('app.batch.service.get_batches_by_batch_status_ids')
    @patch('app.batch.service.passthrough')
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


    @patch('app.batch.service.move_current_data_to_history')
    def test_move_batch_data_to_history_for_submitted_batches(self, mock_move_current_data_to_history):
        """
        Arrange: setup batch_status to Submitted
        Act: called twice once for recently submitted once for after retention period
        Assert: should not move to history before retention period but should move after period
        """
        # Arrange: add submitted state for batch then give two date times
        batch_status = self.mock_data.batch_status
        submitted_id = self.mongodb_client['workflows'].find_one({'label': 'Submitted'})['_id']
        new_time_stamp = datetime.utcnow()
        batch_status['state_history'].insert(0, {'time_stamp': new_time_stamp, 'state': submitted_id})
        self.mongodb_client['batchStatus'].update_one({'_id': batch_status['_id']}, {'$set': batch_status})
        # Act: call when we have a recently submitted batch
        move_batch_data_to_history_for_submitted_batches()
        # Assert:
        mock_move_current_data_to_history.assert_not_called()
        # Act: call when we have a submitted batch after period
        aged_time_stamp = new_time_stamp - timedelta(days=sut_const.SUBMITTED_BATCH_RETENTION_DAYS + 1)
        self.mongodb_client['batchStatus'].update_one(
            {'_id': batch_status['_id']},
            {'$set': {'state_history.0.time_stamp': aged_time_stamp}}
        )
        move_batch_data_to_history_for_submitted_batches()
        # Assert:
        mock_move_current_data_to_history.assert_any_call(batch_id=str(self.mock_data.batch_id))


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down batch service tests")
        tearDownMockData(cls.mongodb_client)



if __name__ == '__main__':
    unittest.main()