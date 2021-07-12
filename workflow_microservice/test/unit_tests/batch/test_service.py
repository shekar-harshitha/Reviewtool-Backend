import unittest
from dataclasses import asdict
from datetime import datetime, timedelta, timezone

from bson import ObjectId

import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock

from app.medical_record.service import MedicalRecord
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
    Batch, get_batches_for_report, move_batch_data_to_history_for_submitted_batches, generate_batch, create_batch,
    get_batch_by_id, get_all_batches, update_batch_by_batch_id, update_batch, get_medical_records,
    get_batches_by_workflow_status_id, upload_batch_training_data,
)
from test.test_helper import (
    random_data_gen as rgen, set_logger, random_data_gen,
)
from manage import microservice_db as mongodb_client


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
            _id=str(ObjectId()),
            type=rgen(str),
            medical_records=[],
            total_charts=rgen(int),
            total_pages=rgen(int),
            metadata=rgen(dict)
        )
        cls.mock_batch_dict = {
            'year': rgen(int),
            'plan': rgen(str),
            'provider': rgen(str),
            'customer': rgen(str),
            'priority': rgen(str),
            'batch_name': rgen(str),
            'state_id': rgen(str),
            '_id': ObjectId(),
            'type': rgen(str),
            'medical_records': [],
            'metadata': rgen(dict)
        }

    def test_generate_batch(self):
        # arrange:
        call_args = {
            'year': 1999,
            'plan': random_data_gen(str),
            'provider': random_data_gen(str),
            'customer': random_data_gen(str),
            'priority': random_data_gen(str),
            '_id': ObjectId()
        }
        # act
        batch_obj = generate_batch(**call_args)
        # assert
        # NOTE: may test further some of the sub-methods called
        self.assertTrue(type(batch_obj) == Batch)

    @patch('app.batch.service.get_batch_by_id')
    @patch('app.batch.service.add_batch')
    @patch('app.batch.service.passthrough')
    def test_create_batch(self, mock_passthrough, mock_add_batch, mock_get_batch_by_id):
        # arrange:
        mock_workflow_id_from_workflow_collection = MagicMock()
        mock_workflow_id_from_workflow_collection_return_value = {'_id': ObjectId()}
        mock_workflow_id_from_workflow_collection.return_value = mock_workflow_id_from_workflow_collection_return_value
        mock_add_or_update_batch_status = MagicMock()
        mock_passthrough.return_value = (
            mock_workflow_id_from_workflow_collection,
            mock_add_or_update_batch_status
        )
        mock_added_batch_id = ObjectId()
        mock_add_batch.return_value = mock_added_batch_id
        mock_retuned_batch = self.mock_batch
        mock_get_batch_by_id.return_value = mock_retuned_batch
        call_args = {
            'year': 1999,
            'plan': random_data_gen(str),
            'provider': random_data_gen(str),
            'customer': random_data_gen(str),
        }
        # act:
        resp = create_batch(**call_args)
        # assert
        mock_add_batch.assert_called_once()
        mock_workflow_id_from_workflow_collection.assert_called_once_with('New')
        mock_add_or_update_batch_status.assert_called_once_with(
            mock_workflow_id_from_workflow_collection_return_value['_id'], mock_added_batch_id
        )

    @patch('app.batch.service.get_batch_dao_by_id')
    def test_get_batch_by_id(self, mock_get_batch_dao_by_id):
        # arrange:
        mock_batch = self.mock_batch_dict
        mock_get_batch_dao_by_id.return_value = mock_batch
        # act:
        res = get_batch_by_id('fake_id')
        # assert
        self.assertEqual(res.batch_name, mock_batch['batch_name'])

    @patch('app.batch.service.get_all_batches_daos')
    def test_get_all_batches(self, mock_get_all_batches_daos):
        # arrange
        mock_resp = (
            [self.mock_batch_dict, self.mock_batch_dict],
            {'total_count': 2}
        )
        mock_get_all_batches_daos.return_value = mock_resp
        pagination_call_arg = {'key': 'val'}
        # act:
        resp_batches, resp_pagination = get_all_batches(pagination_call_arg)
        # assert:
        mock_get_all_batches_daos.assert_called_once_with(pagination=pagination_call_arg)
        self.assertDictEqual(mock_resp[1], resp_pagination)
        self.assertEqual(len(resp_batches), len(mock_resp[0]))

    @patch('app.batch.service.get_batch_by_id')
    @patch('app.batch.service.update_batch_dao')
    def test_update_batch_by_batch_id(self, mock_update_batch_dao, mock_get_batch_by_id):
        # arrange:
        mock_batch = self.mock_batch
        mock_get_batch_by_id.return_value = mock_batch
        priority = 'high'
        metadata = {'a': 1}
        # act:
        update_batch_by_batch_id(ObjectId(), priority=priority, metadata=metadata)
        # assert:
        updated_mock_batch = {**asdict(mock_batch), 'priority': priority, 'metadata': metadata}
        mock_update_batch_dao.assert_called_with(updated_mock_batch)

    @patch('app.batch.service.get_batch_by_id')
    @patch('app.batch.service.update_batch_dao')
    def test_update_batch(self, mock_update_batch_dao, mock_get_batch_by_id):
        # arrange
        mock_batch = self.mock_batch
        # act
        update_batch(mock_batch)
        # assert
        mock_update_batch_dao.assert_called_with(asdict(mock_batch))

    @patch('app.batch.service.get_medical_records_by_batch_id_with_status')
    def test_get_medical_records(self, mock_get_medical_records_by_batch_id_with_status):
        # arrange
        batch_id = self.mock_data.batch_id
        mock_resp = (
            [MedicalRecord(**mr) for mr in self.mock_data.mrs], {'count': len(self.mock_data.mrs)}
        )
        mock_get_medical_records_by_batch_id_with_status.return_value = mock_resp
        # act
        resp, pag_resp = get_medical_records(batch_id)
        # assert
        mock_get_medical_records_by_batch_id_with_status.assert_called_with(
            batch_id, None, None, None
        )
        expected_res = [
            asdict(medical_record)
            for medical_record in mock_resp[0]
        ]
        for expected, actual in zip(expected_res, resp):
            self.assertDictEqual(expected, actual)

    @patch('app.batch.service.get_batches_by_batch_status_ids')
    def test_get_batches_by_workflow_status_id(self, mock_get_batches_by_batch_status_ids):
        # arrange
        workflow_status_id = str(mongodb_client['workflows'].find_one({'label': 'New'})['_id'])
        mock_resp = [self.mock_data.batch]
        mock_get_batches_by_batch_status_ids.return_value = mock_resp
        # act
        resp = get_batches_by_workflow_status_id(workflow_status_id)
        # assert
        mock_get_batches_by_batch_status_ids.assert_called_with(workflow_status_id)
        for expected, actual in zip(mock_resp, resp):
            self.assertDictEqual(asdict(generate_batch(**expected)), actual)

    @patch('app.batch.service.get_batch_training_data_dao')
    @patch('app.batch.service.upload_generator_to_s3')
    def test_upload_batch_training_data(self, mock_upload_generator_to_s3, mock_get_batch_training_data_dao):
        # arrange
        batch_name = self.mock_data.batch['batch_name']
        batch_id = str(self.mock_data.batch_id)
        mock_training_data = (y for y in ['a','b','c'])
        mock_get_batch_training_data_dao.return_value = mock_training_data
        # act
        upload_batch_training_data(batch_id)
        # assert
        mock_upload_generator_to_s3.assert_called_once_with(
            s3_bucket=Config.AWS_ENVIRONMENT_BUCKET,
            s3_key=f'training_data/{batch_name}.json',
            gen_obj=mock_training_data,
            transform_type='ds-data-transform'
        )






    @patch('app.batch.service.upload_batch_training_data')
    @patch('app.batch.service.passthrough')
    def test_update_batch_status_for_completed_medical_records(self,mock_passthrough, mock_upload_batch_training_data):
        # arrange
        mock_workflow_id_from_workflow_collection = MagicMock()
        mock_add_or_update_batch_status = MagicMock()
        mock_get_batches_for_newly_completed_medical_records = MagicMock()
        mock_create_batch_reports_if_not_present = MagicMock()
        mock_passthrough.return_value = (
            mock_workflow_id_from_workflow_collection,
            mock_add_or_update_batch_status,
            mock_get_batches_for_newly_completed_medical_records,
            mock_create_batch_reports_if_not_present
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
        mock_get_batches_for_newly_completed_medical_records.assert_called_once_with(
            stub_returns['mock_workflow_id_from_workflow_collection']['_id'],
            stub_returns['mock_workflow_id_from_workflow_collection']['_id']
        )
        mock_add_or_update_batch_status.assert_has_calls([
            call(stub_returns['mock_workflow_id_from_workflow_collection']['_id'],str(batch['_id']))
            for batch in stub_returns['mock_get_batches_for_newly_completed_medical_records']
        ])
        mock_create_batch_reports_if_not_present.assert_has_calls([
            call(batch_id=str(batch['_id']))
            for batch in stub_returns['mock_get_batches_for_newly_completed_medical_records']
        ])

    @patch('app.batch.service.generate_batch')
    @patch('app.batch.service.get_batches_by_batch_status_ids')
    @patch('app.batch.service.passthrough')
    def test_get_batches_for_report(
            self,
            mock_passthrough,
            mock_get_batches_by_batch_status_ids,
            mock_generate_batch
    ):
        # arrange
        for report_type in ['output','reject']:
            with self.subTest(report_type=report_type):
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
                if report_type == 'output':
                    result = get_batches_for_report(report_type, 'Complete')
                else:
                    result = get_batches_for_report(report_type)
                # assert
                mock_workflow_id_from_workflow_collection.assert_has_calls([
                    call('Complete'),call('In Progress')
                ])
                if report_type == 'output':
                    mock_get_batches_by_batch_status_ids.assert_called_with(['Complete'])
                elif report_type == 'reject':
                    mock_get_batches_by_batch_status_ids.assert_called_with(['Complete', 'In Progress'])
                mock_generate_batch.assert_has_calls([
                    call(**b) for b in stub_returns['mock_get_batches_by_batch_status_ids']
                ])
                expected = [
                    asdict(stub_returns['mock_generate_batch'])
                    for _ in range(len(stub_returns['mock_get_batches_by_batch_status_ids']))
                ]
                for i, e in enumerate(expected):
                    self.assertDictEqual(e, result[i])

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
        new_time_stamp = datetime.now(tz=timezone.utc)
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