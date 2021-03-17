import unittest

from marshmallow import ValidationError

from logger import BaseLogger
import test.constants as tc
from config import Config
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
from parameterized import parameterized
import mongomock
from unittest.mock import patch, Mock, call

from v2.encounter.models import (
    generate_position,
    PositionDAO,
    generate_encounter,
    AttestationDAO,
    EncounterDAO,
    add_encounter,
    get_encounter_dao_by_id,
    get_encounter_daos_by_medical_record_id,
    update_encounter_dao,
    is_valid_encounter_id,
)
from v2.label.models import (
    LabelDAO, generate_label
)
import constants as sut_const
import v2.encounter.constants as mut_const
from dataclasses import dataclass, field, asdict
from bson import ObjectId
import json


#service fakes
mongodb_client = mongomock.MongoClient().db


@patch('v2.encounter.models.db',mongodb_client)
class TestAuthenticationApi(unittest.TestCase):

    log = BaseLogger("Authentication Models Tests")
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
        cls.mock_position_dao = PositionDAO(
            start_page=cls.mock_label_dao,
            end_page=cls.mock_label_dao
        )
        cls.mock_attestation_dao = AttestationDAO(
            user_id=cls.mock_data.qa_admin_user['_id'],
            phase='testing',
            entity_id=cls.mock_data.mr_ids[0],
            type='unit',
            encounter_ids=[],
            comment='nothing to say',
            reason='NA'
        )
        cls.mock_encounter_dao = EncounterDAO(
            medical_record_id=cls.mock_data.mr_ids[0],
            positions=cls.mock_position_dao,
            is_valid='yes',
            vr_recognition_labels=[cls.mock_label_dao],
            vr_attestations=[cls.mock_attestation_dao],
            icd_recognition_labels=[cls.mock_label_dao],
            icd_attestations=[cls.mock_attestation_dao],
            confidence_score=1.0
        )
        cls.mock_encounter_dao = EncounterDAO(
            medical_record_id=ObjectId(),
            positions=cls.mock_position_dao,
            is_valid='yes',
            vr_recognition_labels=[],
            vr_attestations=[],
            icd_recognition_labels=[],
            icd_attestations=[],
            confidence_score=1.0
        )


    @patch("v2.encounter.models.generate_label")
    def test_generate_position(self, mock_generate_label):
        """
        testing we can generate a position successfully
        """
        expected_label = self.mock_label_dao
        mock_generate_label.return_value = expected_label
        start_page_arg = {'deleted':True,'is_valid':False}
        end_page_arg = {'deleted':False,'is_valid':True}
        position_resp = generate_position(start_page=start_page_arg,end_page=end_page_arg)
        mock_generate_label.assert_has_calls([call(**start_page_arg),call(**end_page_arg)])
        self.assertDictEqual(asdict(position_resp.start_page),asdict(expected_label))
        self.assertDictEqual(asdict(position_resp.end_page),asdict(expected_label))


    @parameterized.expand([
        #vr_recognition_labels, vr_attestations, icd_recognition_labels, icd_attestations
        (None,None,None,None),
        ([{}],[{}],[{}],[{}],)
    ])
    @patch('v2.encounter.models.generate_attestation_dao')
    @patch('v2.encounter.models.generate_label')
    @patch('v2.encounter.models.generate_position')
    def test_generate_encounter(self,
        vr_recognition_labels,vr_attestations,icd_recognition_labels,icd_attestations,
        mock_generate_position,mock_generate_label,mock_generate_attestation_dao
    ):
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
        mock_generate_position.return_value = self.mock_position_dao
        mock_generate_label.return_value = self.mock_label_dao
        mock_generate_attestation_dao.return_value = self.mock_attestation_dao
        expected_encounter = EncounterDAO(
            medical_record_id=ObjectId(medical_record_id),
            positions=self.mock_position_dao,
            is_valid=is_valid,
            vr_recognition_labels=[] if vr_recognition_labels is None else [self.mock_label_dao],
            vr_attestations=[] if vr_attestations is None else [self.mock_attestation_dao],
            icd_recognition_labels=[] if icd_recognition_labels is None else [self.mock_label_dao],
            icd_attestations=[] if icd_attestations is None else [self.mock_attestation_dao],
            confidence_score=confidence_score,
            _id=1
        )
        # act
        encounter_resp = generate_encounter(
            medical_record_id=medical_record_id,
            positions=positions,
            confidence_score=confidence_score,
            is_valid=is_valid,
            vr_recognition_labels=vr_recognition_labels,
            vr_attestations=vr_attestations,
            icd_recognition_labels=icd_recognition_labels,
            icd_attestations=icd_attestations,
            id=1
        )
        # assert
        self.assertEqual(mock_generate_position.call_count,1)
        self.assertEqual(mock_generate_label.call_count,
            (0 if vr_recognition_labels is None else len(vr_recognition_labels)) +
            (0 if icd_recognition_labels is None else len(icd_recognition_labels)))
        self.assertEqual(mock_generate_attestation_dao.call_count,
            (0 if vr_attestations is None else len(vr_attestations)) +
            (0 if icd_attestations is None else len(icd_attestations)))
        expected_encounter = asdict(expected_encounter)
        actual_encounter = asdict(encounter_resp)
        # self.assertDictEqual(expected_encounter,actual_encounter)


    @patch('v2.encounter.models.generate_encounter')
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
        encounter_start_page = encounter_end_page = {}
        vr_recognition_labels = [{}]
        # act
        inserted_id = add_encounter(
            medical_record_id=medical_record_id,
            confidence_score=confidence_score,
            encounter_start_page=encounter_start_page,
            encounter_end_page=encounter_end_page,
            vr_recognition_labels=vr_recognition_labels
        )
        # assert
        mock_generate_encounter.assert_called_with(
            medical_record_id,
            {
                mut_const.START_PAGE:encounter_start_page,
                mut_const.END_PAGE:encounter_end_page
            },
            vr_recognition_labels,
            confidence_score
        )
        self.assertIsNotNone(
            mongodb_client[sut_const.ENCOUNTER_COLLECTION].find_one({'_id':ObjectId(inserted_id)}))


    @patch('v2.encounter.models.generate_encounter')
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
        encounter_start_page = encounter_end_page = {}
        vr_recognition_labels = [{}]
        # act & assert
        with self.assertRaises(Exception):
            add_encounter(
                medical_record_id=medical_record_id,
                confidence_score=confidence_score,
                encounter_start_page=encounter_start_page,
                encounter_end_page=encounter_end_page,
                vr_recognition_labels=vr_recognition_labels
            )


    @patch('v2.encounter.models.generate_encounter')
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