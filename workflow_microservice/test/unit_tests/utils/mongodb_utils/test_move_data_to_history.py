import unittest
# system under test imports
from app.utils.mongodb_utils.move_data_to_history import move_current_data_to_history
from config import Config
from test.setup_mock_data import setupMockData, tearDownMockData, setup_high_scale, teardown_high_scale
from test.test_helper import set_logger, get_mongodb_client

sut_config = Config()


class TestMoveDataToHistory(unittest.TestCase):

    log = set_logger("Move Data to History Tests")
    mongodb_client = get_mongodb_client()
    high_scale_ids = None


    @classmethod
    def setUpClass(cls):
        cls.log.info("staging data for move data to history tests")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.high_scale_ids = setup_high_scale(1000, cls.mock_data, cls.mongodb_client)

    def test_move_current_data_to_history(self):
        """
        Arrange: put data in place and get expected values
        Act: call move_current_data_to_history for batch_id
        Assert: call expected assertions for current and history data
        """
        # Act:
        batch_id = str(self.mock_data.batch_id)
        moved_data_result = move_current_data_to_history(batch_id)
        # Assert:
        # attestation
        e_attestation_ids = [*self.mock_data.attestation_ids, *self.high_scale_ids['attestations']]
        res = self.mongodb_client['attestation'].find({'_id': {'$in': e_attestation_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['attestationHistory'].find({'_id': {'$in': e_attestation_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_attestation_ids.sort()
        self.assertListEqual(e_attestation_ids, res)
        self.assertEqual(len(e_attestation_ids), len(moved_data_result['attestation']))
        # batches
        e_batch_ids = [self.mock_data.batch_id]
        res = self.mongodb_client['batches'].find({'_id': {'$in': e_batch_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['batchesHistory'].find({'_id': {'$in': e_batch_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_batch_ids.sort()
        self.assertListEqual(e_batch_ids, res)
        self.assertEqual(len(e_batch_ids), len(moved_data_result['batches']))
        # batch status
        e_batch_status_ids = [self.mock_data.batch_status_id]
        res = self.mongodb_client['batchStatus'].find({'_id': {'$in': e_batch_status_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['batchStatusHistory'].find({'_id': {'$in': e_batch_status_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_batch_status_ids.sort()
        self.assertListEqual(e_batch_status_ids, res)
        self.assertEqual(len(e_batch_status_ids), len(moved_data_result['batchStatus']))
        # encounters
        e_encounter_ids = [*self.mock_data.encounter_ids, *self.high_scale_ids['encounters']]
        res = self.mongodb_client['encounters'].find({'_id': {'$in': e_encounter_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['encountersHistory'].find({'_id': {'$in': e_encounter_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_encounter_ids.sort()
        self.assertListEqual(e_encounter_ids, res)
        self.assertEqual(len(e_encounter_ids), len(moved_data_result['encounters']))
        # encounters status
        e_encounter_status_ids = [self.mock_data.encounter_status_id]
        res = self.mongodb_client['encounterStatus'].find({'_id': {'$in': e_encounter_status_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['encounterStatusHistory'].find({'_id': {'$in': e_encounter_status_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_encounter_status_ids.sort()
        self.assertListEqual(e_encounter_status_ids, res)
        self.assertEqual(len(e_encounter_status_ids), len(moved_data_result['encounterStatus']))
        # label position collection
        e_label_position_ids = self.mock_data.label_position_ids
        res = self.mongodb_client['label_position'].find({'_id': {'$in': e_label_position_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['label_positionHistory'].find({'_id': {'$in': e_label_position_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_label_position_ids.sort()
        self.assertListEqual(e_label_position_ids, res)
        self.assertEqual(len(e_label_position_ids), len(moved_data_result['label_position']))
        # pages collection
        e_ocr_ids = self.mock_data.ocr_ids
        res = self.mongodb_client['pages'].find({'_id': {'$in': e_ocr_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['pagesHistory'].find({'_id': {'$in': e_ocr_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_ocr_ids.sort()
        self.assertListEqual(e_ocr_ids, res)
        self.assertEqual(len(e_ocr_ids), len(moved_data_result['pages']))
        # patients collection
        e_mr_ids = [*self.mock_data.mr_ids,  *self.high_scale_ids['medical_records']]
        res = self.mongodb_client['patients'].find({'_id': {'$in': e_mr_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['patientsHistory'].find({'_id': {'$in': e_mr_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_mr_ids.sort()
        self.assertListEqual(e_mr_ids, res)
        self.assertEqual(len(e_mr_ids), len(moved_data_result['patients']))
        # patients status collection
        e_mr_status_ids = [self.mock_data.mr_status_id]
        res = self.mongodb_client['patientRecordStatus'].find({'_id': {'$in': e_mr_status_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['patientRecordStatusHistory'].find({'_id': {'$in': e_mr_status_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_mr_status_ids.sort()
        self.assertListEqual(e_mr_status_ids, res)
        self.assertEqual(len(e_mr_status_ids), len(moved_data_result['patientRecordStatus']))
        # comments collection
        e_comments_ids = [*self.mock_data.comment_ids,  *self.high_scale_ids['comments']]
        res = self.mongodb_client['comments'].find({'_id': {'$in': e_comments_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['commentsHistory'].find({'_id': {'$in': e_comments_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_comments_ids.sort()
        self.assertListEqual(e_comments_ids, res)
        self.assertEqual(len(e_comments_ids), len(moved_data_result['comments']))
        # icd report collection
        e_icd_report_ids = [self.mock_data.icd_report_id]
        res = self.mongodb_client['reportingIcd'].find({'_id': {'$in': e_icd_report_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['reportingIcdHistory'].find({'_id': {'$in': e_icd_report_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_icd_report_ids.sort()
        self.assertListEqual(e_icd_report_ids, res)
        self.assertEqual(len(e_icd_report_ids), len(moved_data_result['reportingIcd']))
        # reject report collection
        e_reject_report_ids = [self.mock_data.reject_report_id]
        res = self.mongodb_client['reportingReject'].find({'_id': {'$in': e_reject_report_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['reportingRejectHistory'].find({'_id': {'$in': e_reject_report_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_reject_report_ids.sort()
        self.assertListEqual(e_reject_report_ids, res)
        self.assertEqual(len(e_reject_report_ids), len(moved_data_result['reportingReject']))
        # vr report collection
        e_vr_report_ids = [self.mock_data.vr_report_id]
        res = self.mongodb_client['reportingVr'].find({'_id': {'$in': e_vr_report_ids}})
        self.assertEqual(0, res.count())
        res = list(self.mongodb_client['reportingVrHistory'].find({'_id': {'$in': e_vr_report_ids}}))
        res = [i['_id'] for i in res]
        res.sort()
        e_vr_report_ids.sort()
        self.assertListEqual(e_vr_report_ids, res)
        self.assertEqual(len(e_vr_report_ids), len(moved_data_result['reportingVr']))


    @classmethod
    def tearDownClass(cls):
        cls.log.info("removing staged data")
        teardown_high_scale(cls.high_scale_ids, cls.mongodb_client)
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()