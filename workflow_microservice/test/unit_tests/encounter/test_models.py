import unittest

from marshmallow import ValidationError

import test.constants as tc
from config import Config
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
from parameterized import parameterized
import mongomock
from unittest.mock import patch, Mock, call

from app.encounter.models import (
    generate_encounter,
    EncounterDAO,
    add_encounter,
    get_encounter_dao_by_id,
    get_encounter_daos_by_medical_record_id,
    update_encounter_dao,
    is_valid_encounter_id,
)
from app.label.models import (
    LabelDAO, generate_label
)
import constants as sut_const
import app.encounter.constants as mut_const
from dataclasses import dataclass, field, asdict
from bson import ObjectId
import json
from test.test_helper import set_logger


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('app.encounter.models.db',mongodb_client)
class TestEncounterModels(unittest.TestCase):

    log = set_logger("Authentication Models Tests")
    users_collection = tc.COLLECTIONS['users']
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
        # mock dataclasses
        cls.mock_label_dao = LabelDAO(
            label_id=cls.mock_data.label_ids[0],
            locations=[],
            deleted=False,
            is_valid=True
        )
        cls.mock_encounter_dao = EncounterDAO(
            medical_record_id=cls.mock_data.mr_ids[0],
            is_valid='yes',
            confidence_score=1.0
        )
        cls.mock_encounter_dao = EncounterDAO(
            medical_record_id=ObjectId(),
            is_valid='yes',
            confidence_score=1.0
        )


    def test_generate_encounter(self):
        """
        Arrange: setup all mocks and create expected encounter (as well as parameterizing test)
        Act: invoke generate_encounter
        Assert: expected mocks called and returned expected object
        """
        # arrange
        medical_record_id = str(ObjectId())
        positions = {'start':1,'end':2}
        confidence_score = 1.0
        is_valid = 'yes'
        expected_encounter = EncounterDAO(
            medical_record_id=ObjectId(medical_record_id),
            is_valid=is_valid,
            confidence_score=confidence_score,
            _id=-1
        )
        # act
        encounter_resp = generate_encounter(
            medical_record_id=medical_record_id,
            positions=positions,
            confidence_score=confidence_score,
            is_valid=is_valid,
        )
        # assert
        expected_encounter = asdict(expected_encounter)
        actual_encounter = asdict(encounter_resp)
        self.assertDictEqual(expected_encounter,actual_encounter)


    @patch('app.encounter.models.generate_encounter')
    def test_add_encounter(self, mock_generate_encounter):
        """
        Arrange: setup all mocks
        Act: invoke add_encounter
        Assert: expected mocks called and returned expected object
        """
        # arrange
        mock_generate_encounter.return_value = self.mock_encounter_dao
        medical_record_id = str(ObjectId())
        confidence_score = .123
        # act
        inserted_id = add_encounter(
            medical_record_id=medical_record_id,
            confidence_score=confidence_score,
        )
        # assert
        mock_generate_encounter.assert_called_with(
            medical_record_id,
            confidence_score
        )
        self.assertIsNotNone(
            mongodb_client[sut_const.ENCOUNTER_COLLECTION].find_one({'_id':ObjectId(inserted_id)})
        )


    @patch('app.encounter.models.generate_encounter')
    def test_add_encounter_raises_exception(self, mock_generate_encounter):
        """
        Arrange: setup all mocks
        Act: invoke add_encounter
        Assert: expected function raises exception
        """
        # arrange
        mock_generate_encounter.return_value = {}
        medical_record_id = str(ObjectId())
        confidence_score = .123
        # act & assert
        with self.assertRaises(Exception):
            add_encounter(
                medical_record_id=medical_record_id,
                confidence_score=confidence_score,
            )


    @patch('app.encounter.models.generate_encounter')
    def test_get_encounter_dao_by_id(self,mock_generate_encounter):
        """
        Arrange: setup all mocks
        Act: invoke get_encounter_by_id
        Assert: expected mocks called and returned expected object
        """
        # arrange
        mock_generate_encounter.return_value = self.mock_encounter_dao
        expected_encounter = asdict(self.mock_encounter_dao)
        id = self.mock_data.encounter_ids[0]
        # act
        actual_encounter = get_encounter_dao_by_id(str(id))
        # assert
        mock_generate_encounter.assert_called_with(
            **mongodb_client[sut_const.ENCOUNTER_COLLECTION].find_one({'_id':id}))
        self.assertDictEqual(expected_encounter,actual_encounter)


    def test_get_encounter_dao_by_id_raises_exception(self):
        # arrange & act & assert
        with self.assertRaises(Exception):
            get_encounter_dao_by_id(str(ObjectId()))


    def test_get_encounter_daos_by_medical_record_id(self):
        """
        Arrange: get expected encounters
        Act: invoke get_encounter_daos_by_medical_record_id
        Assert: returned expected object
        """
        # arrange
        mr_id = self.mock_data.encounter_mr_id
        expected_encounters = list(mongodb_client[sut_const.ENCOUNTER_COLLECTION]
                                   .find({mut_const.MEDICAL_RECORD_ID:mr_id}))
        # act
        actual_encounters = get_encounter_daos_by_medical_record_id(str(mr_id))
        # assert
        expected_encounter_ids = [str(ee['_id']) for ee in expected_encounters]
        expected_encounter_ids.sort()
        actual_encounter_ids = [str(ae['_id']) for ae in actual_encounters]
        actual_encounter_ids.sort()
        self.assertListEqual(expected_encounter_ids,actual_encounter_ids)


    def test_get_encounter_daos_by_medical_record_id_raises_exception(self):
        # arrange & act & assert
        with self.assertRaises(Exception):
            get_encounter_daos_by_medical_record_id('')


    @parameterized.expand([
        # update
        ({},),
        ({'is_valid':'nope'},),
    ])
    def test_update_encounter_test(self, update):
        """
        Arrange: setup updated encounter object
        Act: invoke update_encounter_dao
        Assert: expect object updated accordingly
        """
        # arrange
        encounter = self.mock_encounter_dao
        encounter_dict = encounter.as_dao_dic().copy()
        inserted_encounter_id =\
            mongodb_client[sut_const.ENCOUNTER_COLLECTION].insert_one(encounter_dict).inserted_id
        updated_encounter_dict = encounter_dict.copy()
        updated_encounter_dict.update(update)
        # act
        update_resp = update_encounter_dao(updated_encounter_dict)
        # assert
        if not update:
            self.assertIsNone(update_resp)
        else:
            self.assertEqual(str(update_resp),str(inserted_encounter_id))
            updated_encoutner = mongodb_client[sut_const.ENCOUNTER_COLLECTION].find_one({'_id':inserted_encounter_id})
            for key,value in update.items():
                self.assertEqual(updated_encoutner[key],value)


    def test_update_encounter_test_raises_exception(self):
        # arrange & act & assert
        with self.assertRaises(Exception):
            update_encounter_dao({})


    def test_is_valid_encounter_id(self):
        """
        Arrange: create several subtest for each case
        Act: invoke is_valid_encounter_id either within expected exception or not depending on expectation
        Assert: expected response and whether exception is raised
        """
        invalid_id = 'abc'
        random_id = str(ObjectId())
        valid_id = str(self.mock_data.encounter_ids[0])
        subtests = [
            # encounter_id, raise, valid, error_msg
            # raises
            (invalid_id,True,False,f"{invalid_id} is not a valid Object id."),
            (random_id,True,False,f"{random_id} is not a valid Encounter id."),
            (valid_id,True,True,None),
            # doesn't raise
            (random_id,False,False,None),
            (valid_id,False,True,None),
        ]
        for encounter_id, raises, valid, error_msg in subtests:
            with self.subTest(encounter_id=encounter_id,raises=raises,valid=valid, error_msg=error_msg):
                # raises exception
                if (not valid) and raises:
                    with self.assertRaises(Exception) as cm:
                        is_valid_encounter_id(encounter_id,raise_exception=raises)
                    self.assertEqual(error_msg,str(cm.exception))
                # doesn't raise exception
                else:
                    is_valid = is_valid_encounter_id(encounter_id, raise_exception=raises)
                    self.assertEqual(is_valid,valid)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()