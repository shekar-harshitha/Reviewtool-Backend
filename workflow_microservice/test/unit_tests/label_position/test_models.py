import unittest
from datetime import datetime, timezone
from bson.json_util import dumps, loads
from marshmallow import ValidationError
import test.constants as tc
from config import Config
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
from parameterized import parameterized
import mongomock
from unittest.mock import patch, Mock, call

from test.test_helper import get_mongodb_client, set_logger
from app.label_position.models import (
    add_label_position_dao, get_label_positions_dao, update_label_position_dao,
    get_label_positions_by_medical_record_id_dao,
    get_annotations_by_encounter_id_dao, get_annotations_by_medical_record_id_dao,
)
from bson import ObjectId


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('app.label_position.models.db',mongodb_client)
class TestLabelPositionModel(unittest.TestCase):

    log = set_logger("Label Position Models Tests")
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
        cls.log.info("setting up authentication models tests")
        cls.mock_data = setupMockData(mongodb_client,True)


    @unittest.skip('need to fix')
    def test_add_label_position_dao(self):
        """
        Testing add label position DAO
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
            'label_id':ObjectId(),
            'service':'vr',
            'locations': [
                {
                    'page_id': ObjectId(),
                    'start_idx': 1,
                    'end_idx':2,
                    'value':'test1',
                    'deleted':False
                },
                {
                    'page_id': ObjectId(),
                    'start_idx': 10,
                    'end_idx':20,
                    'value':'test2',
                    'deleted':True
                }
            ],
            'is_valid':'yes',
            'deleted':True,
            'boundary':'start_page'
        }
        # act
        inserted_id = add_label_position_dao(**call_args)
        # check database
        actual = mongodb_client[self.label_position_collection].find_one({'_id':ObjectId(inserted_id)})
        actual_mod = actual.copy()
        del actual_mod['_id']
        time_stamp_val = actual_mod['time_stamp']
        del actual_mod['time_stamp']
        for loc in actual_mod['locations']:
            del loc['time_stamp']
        self.assertDictEqual(call_args,actual_mod)
        seconds_diff = (time_stamp_val - datetime.now(tz=timezone.utc)).total_seconds()
        self.assertAlmostEqual(0, seconds_diff, delta=5)


    def test_get_label_positions_dao(self):
        """
        Testing get label positions via several queries
        Arrange: arrange many queries to perform
        Act: call get_label_positions_dao
        Assert: compare return against expected
        """
        self.mock_data = resetMockData(mongodb_client)
        # arrange
        label_positions = self.mock_data.label_positions
        queries = [
            (
                {'encounter_id': str(label_positions[0]['encounter_id']),'is_valid':'yes','deleted':False,'service':'vr'},
                {},
                3
            )
        ]
        for query,expected_attributes,expected_count in queries:
            with self.subTest(query=query,expected_attributes=expected_attributes, expected_count=expected_count):
                # act
                label_positions = get_label_positions_dao(**query)
                print(label_positions)
                # assert
                self.assertEqual(expected_count,len(label_positions))
                for k,v in expected_attributes.items():
                    for label_position in label_positions:
                        if type(v) == list:
                            self.assertTrue(label_position[k] in v)
                        else:
                            self.assertEqual(label_position[k],v)



    def test_get_annotations_by_encounter_id_dao(self):
        """
        Testing get label positions via several queries
        Arrange: arrange many queries to perform
        Act: call get_label_positions_dao
        Assert: compare return against expected
        """
        # arrange
        label_positions = self.mock_data.label_positions
        eid = label_positions[0]['encounter_id']
        # act
        resp = get_annotations_by_encounter_id_dao(eid)
        print(dumps(resp))


    def test_get_annotations_by_medical_record_id_dao(self):
        """
        Testing get label positions via several queries
        Arrange: arrange many queries to perform
        Act: call get_label_positions_dao
        Assert: compare return against expected
        """
        # arrange
        print(dumps(mongodb_client['label_position'].find({})))
        mrid = self.mock_data.mr_ids[0]
        # act
        resp = get_annotations_by_medical_record_id_dao(mrid)
        print(dumps(resp))



    def test_get_label_positions_by_medical_record_id_dao(self):
        """
        Testing get label positions by MR ID via several queries
        Arrange: arrange many queries to perform
        Act: call get_label_positions_dao
        Assert: compare return against expected
        """
        # arrange
        self.mock_data = resetMockData(mongodb_client)
        medical_record_id = self.mock_data.mr_ids[0]
        queries = [
            (
                {'medical_record_id': str(medical_record_id), 'boundary': True},
                {'boundary':['start_page','end_page'],'service':'vr'},
                4
            ),
            (
                {'medical_record_id': str(medical_record_id),'is_valid':'yes','deleted':False,'service':'vr'},
                {},
                6
            )
        ]
        for query,expected_attributes,expected_count in queries:
            with self.subTest(query=query,expected_attributes=expected_attributes, expected_count=expected_count):
                print(dumps(mongodb_client['label_position'].find({})))
                print(query)
                # act
                label_positions = get_label_positions_by_medical_record_id_dao(**query)
                print(dumps(label_positions))
                # assert
                self.assertEqual(expected_count,len(label_positions))
                for k,v in expected_attributes.items():
                    for label_position in label_positions:
                        if type(v) == list:
                            self.assertTrue(label_position[k] in v)
                        else:
                            self.assertEqual(label_position[k],v)


    @unittest.skip('NEED TO FIX')
    def test_update_label_positions_dao(self):
        """
        Testing update label position
        Arrange: get existing label position and update from this
        """
        self.maxDiff=None
        # arrange
        orig_lp = self.mock_data.label_positions[0]
        updated_lp = {**orig_lp,
            **{
                'deleted':True,
                'is_valid':'no'
            }
        }
        new_location = {'page_id':ObjectId(),'start_idx':1,'end_idx':5,
                        'value':'idk','deleted':True,'time_stamp':datetime.strptime('20210315','%Y%m%d')}
        updated_lp['locations'].insert(0,new_location)
        # act
        updated_id = update_label_position_dao(updated_lp)
        actual = mongodb_client[self.label_position_collection].find_one({'_id': ObjectId(updated_id)})
        # assert
        self.assertDictEqual(updated_lp,actual)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()