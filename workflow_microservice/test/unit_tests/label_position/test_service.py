import unittest
from datetime import datetime, timezone
from marshmallow import ValidationError
import test.constants as tc
from config import Config
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
from parameterized import parameterized
import mongomock
from unittest.mock import patch, Mock, call, MagicMock

from test.test_helper import random_data_gen, set_logger
from app.label.service import Label
from app.label_position.service import (
    add_label_position, get_label_positions, update_label_position_dao, generate_label_position, add_label_positions,
    update_label_position, get_label_position, get_labels_positions_boundary, LabelPositionBoundary,
    get_positions_page_id, save_create_encounter_label_locations, save_labels
)
from app.label.models import (
    LabelDAO, generate_label
)
import constants as sut_const
import app.label_position.constants as mut_const
from dataclasses import dataclass, field, asdict
from bson import ObjectId
import json


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('app.label_position.models.db',mongodb_client)
class TestLabelPositionModel(unittest.TestCase):

    log = set_logger("Label Position Service Tests")
    label_position_collection = tc.COLLECTIONS['label_position']
    sut_config = Config()
    mock_data = None


    @classmethod
    def setUpClass(cls):
        """
        Setting up the following:
            - mock data into mock database
            - encounter model objects such as LabelDAO, PositionDAO ect.
        """
        cls.log.info("setting up authentication service tests")
        cls.mock_data = setupMockData(mongodb_client,True)


    @patch('app.label_position.service.add_label_position_dao')
    def test_add_label_position(self, mock_add_label_position_dao):
        """
        Testing add label position
        Arrange: create call args
        Act: call add_label_position_dao
        Assert: get inserted DB object by ID and compare against expected
        """
        # arrange
        medical_record_id = ObjectId()
        encounter_id = ObjectId()
        call_args = {
            'medical_record_id': medical_record_id,
            'encounter_id': encounter_id,
            'label_id': ObjectId(),
            'service': 'vr',
            'locations': [
                {
                    'page_id': ObjectId(),
                    'start_idx': 1,
                    'end_idx': 2,
                    'value': 'test1',
                    'deleted': False
                }
            ],
            'is_valid': 'yes',
            'deleted': True,
            'boundary': 'start_page',
            'time_stamp': datetime.now(tz=timezone.utc)
        }
        insert_label_position = generate_label_position(**call_args)
        dao_return = ObjectId()
        mock_add_label_position_dao.return_value = dao_return
        # act
        inserted_id = add_label_position(insert_label_position)
        # check database
        mock_add_label_position_dao.assert_called_with(**asdict(insert_label_position))
        self.assertEqual(dao_return,inserted_id)


    @patch('app.label_position.service.add_label_position')
    def test_add_label_positions(self, mock_add_label_position):
        """
        Testing add label positions
        Arrange: create call args
        Act: call add_label_position_dao
        Assert: get inserted DB object by ID and compare against expected
        """
        # arrange
        medical_record_id = ObjectId()
        encounter_id = ObjectId()
        call_arg = {
            'medical_record_id': medical_record_id,
            'encounter_id': encounter_id,
            'label_id': ObjectId(),
            'service': 'vr',
            'locations': [
                {
                    'page_id': ObjectId(),
                    'start_idx': 1,
                    'end_idx': 2,
                    'value': 'test1',
                    'deleted': False
                }
            ],
            'is_valid': 'yes',
            'deleted': True,
            'boundary': 'start_page',
            'time_stamp': datetime.now(tz=timezone.utc)
        }
        call_args = [generate_label_position(**call_arg),generate_label_position(**call_arg)]
        add_return = ObjectId()
        mock_add_label_position.return_value = add_return
        # act
        inserted_ids = add_label_positions(call_args)
        # check database
        mock_add_label_position.assert_has_calls([call(call_args_i) for call_args_i in call_args])
        self.assertListEqual([add_return,add_return],inserted_ids)


    @patch('app.label_position.service.update_label_position_dao')
    def test_update_label_position(self,mock_update_label_position_dao):
        """
        Testing update label possition
        """
        # arrange
        return_mock_id = ObjectId()
        mock_update_label_position_dao.return_value = return_mock_id
        call_arg = {
            '_id':ObjectId(),
            'medical_record_id': ObjectId(),
            'encounter_id': ObjectId(),
            'label_id': ObjectId(),
            'service': 'vr',
            'locations': [
                {
                    'page_id': ObjectId(),
                    'start_idx': 1,
                    'end_idx': 2,
                    'value': 'test1',
                    'deleted': False
                }
            ],
            'is_valid': 'yes',
            'deleted': True,
            'boundary': 'start_page',
            'time_stamp': datetime.now(tz=timezone.utc)
        }
        label_position_update = generate_label_position(**call_arg)
        # act
        resp = update_label_position(label_position_update)
        # assert
        self.assertEqual(return_mock_id,resp)
        mock_update_label_position_dao.assert_called_with(asdict(label_position_update))


    @patch('app.label_position.service.get_label_positions_dao')
    def test_get_label_positions(self,mock_get_label_positions_dao):
        """
        Testing get label positions
        Arrange: arrange many queries to perform
        Act: call get_label_positions
        Assert: compare return against expected
        """
        # arrange
        mock_return_dao = [self.mock_data.label_positions[0]]
        mock_get_label_positions_dao.return_value = mock_return_dao
        call_args = {
            'encounter_id':ObjectId(),
            'label_id':ObjectId(),
            'service':'vr',
            'is_valid':'yes',
            'deleted':True,
            'boundary':None,
            'exclude_boundary': None,
            'include_label_name':False,
            'label_name': None
        }
        # act
        resp = get_label_positions(**call_args)
        # assert
        mock_get_label_positions_dao.assert_called_with(**call_args)
        self.assertListEqual(
            [asdict(generate_label_position(**mrd)) for mrd in mock_return_dao],
            [asdict(r) for r in resp]
        )


    @patch('app.label_position.service.get_label_positions')
    def test_get_label_position(self,mock_get_label_positions):
        """
        Testing get single label positions
        Arrange: arrange many queries to perform
        Act: call get_label_position
        Assert: compare return against expected
        """
        # arrange
        mock_return_dao = [generate_label_position(**self.mock_data.label_positions[0])]
        mock_get_label_positions.return_value = mock_return_dao
        call_args = {
            'encounter_id':ObjectId(),
            'label_id':ObjectId(),
            'service':'vr',
            'is_valid':'yes',
            'deleted':True,
            'boundary':None,
            'include_label_name':False,
            'label_name': None
        }
        # act
        resp = get_label_position(**call_args)
        # assert
        mock_get_label_positions.assert_called_with(**call_args)
        self.assertEqual(mock_return_dao[0],resp)



    @unittest.skip('NEED TO FIX')
    @patch('app.label_position.service.get_label_positions')
    def test_get_label_position_boundary(self,mock_get_label_positions):
        """
        Testing get single label positions
        Arrange: arrange many queries to perform
        Act: call get_label_position
        Assert: compare return against expected
        """
        # arrange
        mock_return_dao = [
            generate_label_position(**self.mock_data.label_positions[2]), # encounter start
            generate_label_position(**self.mock_data.label_positions[3]) # encounter end
        ]
        mock_get_label_positions.return_value = mock_return_dao
        call_args = {
            'encounter_id':ObjectId(),
        }
        # act
        resp = get_labels_positions_boundary(**call_args)
        # assert
        mock_get_label_positions.assert_called_with(**{**call_args,'boundary':True})
        expected = LabelPositionBoundary(start_page=mock_return_dao[0],end_page=mock_return_dao[1])
        self.assertDictEqual(asdict(expected),asdict(resp))


    @patch('app.label_position.service.get_labels_positions_boundary')
    def test_get_positions_page_id(self,mock_get_labels_positions_boundary):
        # arrange
        mock_return_dao = [
            generate_label_position(**self.mock_data.label_positions[2]),  # encounter start
            generate_label_position(**self.mock_data.label_positions[3])  # encounter end
        ]
        mock_boundary = LabelPositionBoundary(start_page=mock_return_dao[0],end_page=mock_return_dao[1])
        mock_get_labels_positions_boundary.return_value = mock_boundary
        call_args = str(ObjectId())
        # act
        resp = get_positions_page_id(call_args)
        # assert
        mock_get_labels_positions_boundary.assert_called_with(call_args)
        expected = (
            mock_boundary.start_page.locations[0].page_id,
            mock_boundary.end_page.locations[0].page_id
        )
        self.assertListEqual(list(expected),list(resp))


    @patch('app.label_position.service.add_label_positions')
    def test_save_create_encounter_label_locations(self, mock_add_label_positions):
        """
        Arrange: get together call args and mock the return for add_label_positions
        Act: call method
        Assert: mock has correct call and the return of function
        """
        # Arrange:
        call_args = {
            'medical_record_id': str(ObjectId()),
            'encounter_id': str(ObjectId()),
            'encounter_start': random_data_gen(Label),
            'encounter_end': random_data_gen(Label),
            'vr_labels': [random_data_gen(Label) for _ in range(2)]
        }
        expected_return = [ObjectId(),ObjectId()]
        mock_add_label_positions.return_value = expected_return
        # Act:
        actual_ret = save_create_encounter_label_locations(**call_args)
        # Assert:
        label_positions_added = mock_add_label_positions.call_args[0][0]
        # print(label_positions_added)
        for lpa in label_positions_added:
            self.assertEqual(mut_const.VR_SERVICE, lpa.service)
            self.assertEqual(call_args['medical_record_id'], lpa.medical_record_id)
            self.assertEqual(call_args['encounter_id'], lpa.encounter_id)
        start_lp = label_positions_added[0]
        end_lp = label_positions_added[1]
        self.assertEqual(mut_const.BOUNDARY_START,start_lp.boundary)
        self.assertEqual(mut_const.BOUNDARY_END,end_lp.boundary)
        actual_ret.sort()
        expected_return.sort()
        self.assertListEqual(expected_return, actual_ret)


    @patch('app.label_position.service.add_label_positions')
    def test_save_labels(self, mock_add_label_positions):
        """
        Arrange: get together call args and mock the return for add_label_positions
        Act: call method
        Assert: mock has correct call and the return of function
        """
        # Arrange:
        call_args = {
            'medical_record_id': str(ObjectId()),
            'encounter_id': str(ObjectId()),
            'service': mut_const.ICD_SERVICE,
            'labels': [random_data_gen(Label) for _ in range(2)]
        }
        expected_return = [ObjectId(),ObjectId()]
        mock_add_label_positions.return_value = expected_return
        # Act:
        actual_ret = save_labels(**call_args)
        # Assert:
        label_positions_added = mock_add_label_positions.call_args[0][0]
        # print(label_positions_added)
        for lpa in label_positions_added:
            self.assertEqual(call_args['service'], lpa.service)
            self.assertEqual(call_args['medical_record_id'], lpa.medical_record_id)
            self.assertEqual(call_args['encounter_id'], lpa.encounter_id)
        actual_ret.sort()
        expected_return.sort()
        self.assertListEqual(expected_return,actual_ret)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()