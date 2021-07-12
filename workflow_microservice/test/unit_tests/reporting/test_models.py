import unittest
from datetime import datetime
import test.constants as tc
from unittest.mock import patch, Mock, call, MagicMock
from app.workflow.models import workflow_id_from_workflow_collection
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
# system under test imports
from config import Config
from test.test_helper import set_logger, random_data_gen
sut_config = Config()
import constants as sut_const
import app.reporting.constants as mut_const
from app.reporting.models import (
    generate_reject_report_dao, save_vr_report_entry_dao, save_icd_report_entry_dao, get_vr_report_entry_dao_by_id,
    get_vr_report_entry_dao_by_medical_record_id, get_icd_report_entry_dao_by_batch_id,
    get_icd_report_entry_dao_by_medical_record_id, get_vr_report_entry_dao_by_batch_id,
    get_vr_report_entry_dao_by_encounter_id, get_icd_report_entry_dao_by_encounter_id,
    get_icd_report_entry_dao_by_encounter_id_and_icd_code, update_vr_report_entry_dao, update_icd_report_entry_dao,
    delete_vr_report_entry_for_encounter_id, delete_icd_report_entry_for_encounter_id,
    delete_report_entries_daos_for_encounter_id, delete_vr_report_entry_for_medical_record_id,
    delete_icd_report_entry_for_medical_record_id, delete_report_entries_daos_for_medical_record_id,
    upsert_reject_entry_dao, get_reject_report_entries_by_batch_id, get_reject_report, upsert_reject_report,
    delete_reject_report, get_encounter_ids_without_vr_reports, get_encounter_ids_without_icd_reports,
    get_unique_mr_count_on_vr_report_by_batch_id_dao,
)
from manage import microservice_db as mongodb_client


@patch('app.reporting.models.db',mongodb_client)
class TestReportingModels(unittest.TestCase):

    log = set_logger("Reporting Models Tests")

    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up reporting models tests")
        cls.mock_data = setupMockData(mongodb_client)

    def test_save_vr_report_entry_dao(self):
        # arrange:
        call_args = {
            'batch_id': self.mock_data.batch_id,
            'medical_record_id': self.mock_data.mrs[0]['_id'],
            'file_name': self.mock_data.mrs[0]['file_name'],
            'encounter_id': self.mock_data.encounter_ids[0],
            'status': random_data_gen(str)
        }
        # act:
        save_vr_report_entry_dao(**call_args)
        # assert:
        self.assertIsNotNone(mongodb_client['reportingVr'].find_one({
            'encounter_id': call_args['encounter_id'],
            'status': call_args['status']
        }))

    def test_save_icd_report_entry_dao(self):
        # arrange:
        call_args = {
            'batch_id': self.mock_data.batch_id,
            'medical_record_id': self.mock_data.mrs[0]['_id'],
            'file_name': self.mock_data.mrs[0]['file_name'],
            'encounter_id': self.mock_data.encounter_ids[0],
            'status': random_data_gen(str),
            'icd_code': mongodb_client['commercialModelMapping'].find_one()['icd_code']
        }
        # act:
        save_icd_report_entry_dao(**call_args)
        # assert:
        self.assertIsNotNone(mongodb_client['reportingIcd'].find_one({
            'encounter_id': call_args['encounter_id'],
            'status': call_args['status'],
            'icd_code': call_args['icd_code']
        }))

    def test_get_vr_report_entry_dao_by_id(self):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        vr_report_entry_id = self.mock_data.vr_report_id
        # act:
        resp = get_vr_report_entry_dao_by_id(vr_report_entry_id)
        # assert:
        self.assertEqual(vr_report_entry_id, resp['_id'])

    def test_get_vr_report_entry_dao_by_medical_record_id(self):
        # arrange:
        mr_id = self.mock_data.mr_ids[0]
        # act:
        resp = get_vr_report_entry_dao_by_medical_record_id(mr_id)
        # assert:
        self.assertEqual(len(list(mongodb_client['reportingVr'].find({'medical_record_id': mr_id}))), len(list(resp)))

    def test_get_icd_report_entry_dao_by_batch_id(self):
        # arrange:
        batch_id = self.mock_data.batch_id
        # act:
        resp = get_icd_report_entry_dao_by_batch_id(batch_id)
        # assert:
        self.assertEqual(len(list(mongodb_client['reportingVr'].find({'batch_id': batch_id}))), len(list(resp)))

    def test_get_icd_report_entry_dao_by_medical_record_id(self):
        # arrange:
        mr_id = self.mock_data.mr_ids[0]
        # act:
        resp = get_icd_report_entry_dao_by_medical_record_id(mr_id)
        # assert:
        self.assertEqual(len(list(mongodb_client['reportingVr'].find({'medical_record_id': mr_id}))), len(list(resp)))

    def test_get_vr_report_entry_dao_by_batch_id(self):
        # arrange:
        batch_id = self.mock_data.batch_id
        # act:
        resp = get_vr_report_entry_dao_by_batch_id(batch_id)
        # assert:
        # completed mr ids
        completed_mr_ids = [mrs['medical_record_id'] for mrs in mongodb_client['patientRecordStatus'].find({
            'batch_id': batch_id,
            'state_history.0.state': workflow_id_from_workflow_collection('Complete')["_id"]
        })]
        expected_vr_reports = mongodb_client['reportingVr'].find({'medical_record_id': {'$in': completed_mr_ids}})
        self.assertEqual(len(list(expected_vr_reports)), len(list(resp)))

    def test_get_vr_report_entry_dao_by_encounter_id(self):
        self.mock_data = resetMockData(mongodb_client)
        # arrange:
        encounter_id = self.mock_data.encounter_ids[0]
        # act:
        resp = get_vr_report_entry_dao_by_encounter_id(encounter_id)
        # assert:
        self.assertDictEqual(self.mock_data.vr_report, resp)

    def test_get_icd_report_entry_dao_by_encounter_id(self):
        # arrange:
        encounter_id = self.mock_data.encounter_ids[0]
        # act:
        resp = get_icd_report_entry_dao_by_encounter_id(encounter_id)
        # assert:
        self.assertEqual(
            len(list(mongodb_client['reportingIcd'].find({'encounter_id': encounter_id}))),
            len(list(resp))
        )

    def test_get_icd_report_entry_dao_by_encounter_id_and_icd_code(self):
        # arrange:
        icd_report_entry = self.mock_data.icd_report
        encounter_id = icd_report_entry['encounter_id']
        icd_code = icd_report_entry['icd_code']
        # act:
        resp = get_icd_report_entry_dao_by_encounter_id_and_icd_code(encounter_id, icd_code)
        # assert:
        self.assertDictEqual(icd_report_entry, resp)

    def test_update_vr_report_entry_dao(self):
        # arrange:
        vr_report = self.mock_data.vr_report
        patient_name = random_data_gen(str)
        vr_report['patient_name'] = patient_name
        # act:
        update_vr_report_entry_dao(vr_report)
        # assert:
        self.assertEqual(
            patient_name,
            mongodb_client['reportingVr'].find_one({'_id': vr_report['_id']})['patient_name']
        )

    def test_update_icd_report_entry_dao(self):
        # arrange:
        icd_report = self.mock_data.icd_report
        icd_code = random_data_gen(str)
        icd_report['icd_code'] = icd_code
        # act:
        update_icd_report_entry_dao(icd_report)
        # assert:
        self.assertEqual(
            icd_code,
            mongodb_client['reportingIcd'].find_one({'_id': icd_report['_id']})['icd_code']
        )

    def test_delete_vr_report_entry_for_encounter_id(self):
        # arrange:
        encounter_id = self.mock_data.encounter_ids[0]
        initial_count = mongodb_client['reportingVr'].find({'encounter_id': encounter_id}).count()
        # act:
        deleted_count = delete_vr_report_entry_for_encounter_id(encounter_id)
        # restore:
        self.mock_data = resetMockData(mongodb_client)
        # assert:
        self.assertEqual(initial_count, deleted_count)

    def test_delete_icd_report_entry_for_encounter_id(self):
        # arrange:
        encounter_id = self.mock_data.encounter_ids[0]
        initial_count = mongodb_client['reportingIcd'].find({'encounter_id': encounter_id}).count()
        # act:
        deleted_count = delete_icd_report_entry_for_encounter_id(encounter_id)
        # restore:
        self.mock_data = resetMockData(mongodb_client)
        # assert:
        self.assertEqual(initial_count, deleted_count)

    def test_delete_report_entries_daos_for_encounter_id(self):
        # arrange:
        encounter_id = self.mock_data.encounter_ids[0]
        initial_cont = mongodb_client['reportingIcd'].find({'encounter_id': encounter_id}).count() + \
            mongodb_client['reportingVr'].find({'encounter_id': encounter_id}).count()
        # act:
        deleted_count = delete_report_entries_daos_for_encounter_id(encounter_id)
        # restore:
        self.mock_data = resetMockData(mongodb_client)
        # assert:
        self.assertEqual(initial_cont, deleted_count)

    def test_delete_vr_report_entry_for_medical_record_id(self):
        # arrange:
        medical_record_id = self.mock_data.mr_ids[0]
        initial_count = mongodb_client['reportingVr'].find({'medical_record_id': medical_record_id}).count()
        # act:
        deleted_count = delete_vr_report_entry_for_medical_record_id(medical_record_id)
        # restore:
        self.mock_data = resetMockData(mongodb_client)
        # assert:
        self.assertEqual(initial_count, deleted_count)

    def test_delete_icd_report_entry_for_medical_record_id(self):
        # arrange:
        medical_record_id = self.mock_data.mr_ids[0]
        initial_count = mongodb_client['reportingIcd'].find({'medical_record_id': medical_record_id}).count()
        # act:
        deleted_count = delete_icd_report_entry_for_medical_record_id(medical_record_id)
        # restore:
        self.mock_data = resetMockData(mongodb_client)
        # assert:
        self.assertEqual(initial_count, deleted_count)

    def test_delete_report_entries_daos_for_medical_record_id(self):
        # arrange:
        medical_record_id = self.mock_data.mr_ids[0]
        initial_cont = mongodb_client['reportingIcd'].find({'medical_record_id': medical_record_id}).count() + \
            mongodb_client['reportingVr'].find({'medical_record_id': medical_record_id}).count()
        # act:
        deleted_count = delete_report_entries_daos_for_medical_record_id(medical_record_id)
        # restore:
        self.mock_data = resetMockData(mongodb_client)
        # assert:
        self.assertEqual(initial_cont, deleted_count)

    def test_upsert_reject_entry_dao(self):
        # arrange:
        reject_report = self.mock_data.reject_report
        reason = 'Testing Method upsert_reject_entry_dao'
        reject_report['reason'] = reason
        # act:
        upsert_reject_entry_dao(**reject_report)
        # assert:
        self.assertEqual(
            reason,
            mongodb_client['reportingReject'].find_one({'_id': reject_report['_id']})['reason']
        )

    def test_get_reject_report_entries_by_batch_id(self):
        # arrange:
        batch_id = self.mock_data.batch_id
        # act:
        resp = get_reject_report_entries_by_batch_id(batch_id)
        # assert:
        self.assertEqual(
            len(list(mongodb_client['reportingReject'].find({'batch_id': batch_id}))),
            len(list(resp))
        )

    def test_get_reject_report(self):
        # arrange:
        self.mock_data = resetMockData(mongodb_client)
        filter = {'batch_id': self.mock_data.batch_id}
        # act:
        resp = get_reject_report(**filter)
        # assert:
        self.assertEqual(
            len(list(mongodb_client['reportingReject'].find(filter))),
            len(list(resp))
        )

    def test_upsert_reject_report(self):
        # arrange:
        reject_report = self.mock_data.reject_report
        reason = 'Testing Method upsert_reject_entry_dao'
        reject_report['reason'] = reason
        # act:
        upsert_reject_report(**reject_report)
        # assert:
        self.assertEqual(
            reason,
            mongodb_client['reportingReject'].find_one({'_id': reject_report['_id']})['reason']
        )

    def test_delete_reject_report(self):
        # arrange:
        filter = {'_id': self.mock_data.reject_report['_id']}
        # act:
        delete_reject_report(**filter)
        deleted_value = mongodb_client['reportingReject'].find_one(filter)
        # restore:
        self.mock_data = resetMockData(mongodb_client)
        # assert:
        self.assertIsNone(deleted_value)

    def test_get_encounter_ids_without_vr_reports(self):
        # arrange:
        self.mock_data = resetMockData(mongodb_client)
        medical_record_id = self.mock_data.mr_ids[0]
        # act:
        resp = get_encounter_ids_without_vr_reports(medical_record_id=medical_record_id)
        # assert:
        # NOTE: closely tied to state of test data
        # TODO: come back and finish later (need to add completed mr statuses)
        self.assertEqual(list, type(list(resp)))

    def test_get_encounter_ids_without_icd_reports(self):
        # arrange:
        self.mock_data = resetMockData(mongodb_client)
        medical_record_id = self.mock_data.mr_ids[0]
        # act:
        resp = get_encounter_ids_without_icd_reports(medical_record_id=medical_record_id)
        # assert:
        # NOTE: closely tied to state of test data
        # TODO: come back and finish later (need to add completed mr statuses)
        self.assertEqual(list, type(resp))

    def test_get_unique_mr_count_on_vr_report_by_batch_id_dao(self):
        # arrange:
        mongodb_client['patientRecordStatus'].update_one(
            {'_id': self.mock_data.mr_status_id},
            {'$push': {'state_history': {
                'state': workflow_id_from_workflow_collection('Complete')['_id'],
                'timestamp': datetime.now()
            }}}
        )
        batch_id = self.mock_data.batch_id
        # act:
        resp = get_unique_mr_count_on_vr_report_by_batch_id_dao(batch_id)
        # assert:
        # TODO: come back and finish later (need to add completed mr statuses)
        self.assertEqual(int, type(resp))

    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down reporting models tests")
        tearDownMockData(mongodb_client)


if __name__ == '__main__':
    unittest.main()