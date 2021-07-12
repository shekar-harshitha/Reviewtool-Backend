import unittest
import requests
import test.constants as test_const
from app.workflow.models import workflow_id_from_workflow_collection
from config import Config
from test.test_helper import (
    get_mongodb_client,
    get_auth, set_logger,
)
from test.setup_mock_data import (
    setupMockData,
    tearDownMockData,
    MockMetaData,
    resetMockData
)
from bson.json_util import dumps
from bson import ObjectId
from parameterized import parameterized


class TestReportingApi(unittest.TestCase):

    log = set_logger("Reporting API Tests")
    reporting_vr_collection = test_const.COLLECTIONS['reporting_vr']
    reporting_icd_collection = test_const.COLLECTIONS['reporting_icd']
    reporting_reject_collection = test_const.COLLECTIONS['reporting_reject']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up Reporting API test")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


    @unittest.skip('NOT RETURNING DATA...NEED TO FIX TEST CASE')
    def test_get_output_report(self):
        self.mock_data = resetMockData(self.mongodb_client)
        self.mongodb_client['patients'].update_one(
            {'_id': self.mock_data.mr_ids[0]},
            {'$set': {
                'state_id': workflow_id_from_workflow_collection("Complete")["_id"]
            }}
        )
        batch_id = self.mock_data.batch_id
        path = test_const.REPORTING_PATHS['get_output_report'].replace('<batch_id>', str(batch_id))
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        report = resp.json()['report']
        self.assertGreater(len(report), 0)
        first_record = report[0]
        # checking just a few fields on returned record
        self.assertEqual(first_record['batchId'], str(self.mock_data.batch_id))
        self.assertEqual(first_record['medicalRecordId'], str(self.mock_data.mr_ids[0]))


    def test_get_reject_report(self):
        self.mock_data = resetMockData(self.mongodb_client)
        batch_id = self.mock_data.batch_id
        path = test_const.REPORTING_PATHS['get_reject_report'].replace('<batch_id>',str(batch_id))
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        report = resp.json()['report']
        self.assertGreater(len(report),0)
        first_record = report[0]
        # checking just a few fields on returned record
        self.assertEqual(first_record['batchId'], str(self.mock_data.batch_id))
        self.assertEqual(first_record['medicalRecordId'], str(self.mock_data.mr_ids[0]))


    def test_get_encounter_vr_report_entry(self):
        self.mock_data = resetMockData(self.mongodb_client)
        encounter_id = self.mock_data.encounter_ids[0]
        path = test_const.REPORTING_PATHS['get_encounter_vr_report'].replace('<encounter_id>',str(encounter_id))
        resp = requests.get(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        entry = resp.json()
        print(entry)
        # checking just a few fields on returned record
        self.assertEqual(entry['batchId'], str(self.mock_data.batch_id))
        self.assertEqual(entry['medicalRecordId'], str(self.mock_data.mr_ids[0]))


    def test_create_encounter_vr_report_entry(self):
        self.mock_data = resetMockData(self.mongodb_client)
        encounter_id = self.mock_data.encounter_ids[-1]
        path = test_const.REPORTING_PATHS['create_encounter_vr_report'].replace('<encounter_id>',str(encounter_id))
        resp = requests.post(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        # assert against saved encounter in database
        db_report = self.mongodb_client[test_const.COLLECTIONS['reporting_vr']].find_one({'encounter_id':encounter_id})
        self.assertEqual(str(db_report['medical_record_id']), str(self.mock_data.encounter_mr_id))
        self.assertEqual(str(db_report['batch_id']), str(self.mock_data.batch_id))


    def test_save_encounter_vr_report_update_entry(self):
        self.mock_data = resetMockData(self.mongodb_client)
        encounter_id = self.mock_data.encounter_ids[0]
        update = {'patientName':'Tester','status':'Complete'}
        path = test_const.REPORTING_PATHS['put_encounter_vr_report'].replace('<encounter_id>',str(encounter_id))
        resp = requests.put(url=test_const.HOST_SERVER+path,json=update,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        # assert against updated vr report in database
        db_report = self.mongodb_client[test_const.COLLECTIONS['reporting_vr']].find_one({'encounter_id': encounter_id})
        self.assertEqual(update['patientName'],db_report['patient_name'])
        self.assertEqual(update['status'],db_report['status'])


    def test_delete_encounter_report_entry(self):
        self.mock_data = resetMockData(self.mongodb_client)
        encounter_id = self.mock_data.encounter_ids[0]
        path = test_const.REPORTING_PATHS['delete_encounter_report'].replace('<encounter_id>', str(encounter_id))
        resp = requests.delete(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        db_report = self.mongodb_client[test_const.COLLECTIONS['reporting_vr']].find_one({'encounter_id': encounter_id})
        self.assertIsNone(db_report)


    def test_create_encounter_icd_report_entry(self):
        self.mock_data = resetMockData(self.mongodb_client)
        encounter_id = self.mock_data.encounter_ids[0]
        path = test_const.REPORTING_PATHS['create_encounter_icd_report'].replace('<encounter_id>',str(encounter_id))
        resp = requests.post(url=test_const.HOST_SERVER+path,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        # assert against saved encounter in database
        db_reports = list(self.mongodb_client[test_const.COLLECTIONS['reporting_icd']].find(
            {'encounter_id':encounter_id}))
        icd_labels = list(self.mongodb_client[test_const.COLLECTIONS['label_position']].find(
            {'encounter_id':encounter_id, 'service': 'icd'}))
        # assert report created for each encounter
        self.assertEqual(len(icd_labels), len(db_reports))
        first_report = db_reports[0]
        self.assertEqual(str(first_report['medical_record_id']), str(self.mock_data.encounter_mr_id))
        self.assertEqual(str(first_report['batch_id']), str(self.mock_data.batch_id))


    def test_validate_medical_record_for_report_for_reject_report(self):
        """Test app.reporting.controller.validate_medical_record_for_report
        with reject report context

        Validate a 200 response.
        Validate after api call reporting validated field is true.
        Validate after api call Attestation is created for
            medical record of type 'Reject Validation'.
        """
        # reset mock data base
        self.mock_data = resetMockData(self.mongodb_client)
        self.user_auth = get_auth(self.mock_data.qa_admin_user['username'], self.mock_data.qa_admin_user['password'])

        # stage reject report
        staged_reject_report = self.mock_data.reject_report
        medical_record_id = str(staged_reject_report['medical_record_id'])

        # get api path to test
        path = test_const.REPORTING_PATHS['validate_medical_record_for_report'].replace(
            '<medical_record_id>', str(medical_record_id))
        attestation_data = {
            'attestationType': 'Testing',
            'phase': '1',
            'reason': 'IDK',
            'comment': 'just testing'
        }
        resp = requests.put(url=test_const.HOST_SERVER + path, json=attestation_data, headers=self.user_auth)

        # validate 200 response
        self.assertEqual(200, resp.status_code)

        # validate reject report validated is true in DB
        db_reject_report = self.mongodb_client[test_const.COLLECTIONS['reporting_reject']].find_one(
            {'medical_record_id': ObjectId(medical_record_id)})

        self.assertEqual(True, db_reject_report['validated'])

        # validate attestation was created
        attestation_entity = self.mongodb_client[test_const.COLLECTIONS['attestations']].find_one(
            {
                'entity_id': ObjectId(medical_record_id),
                'type': 'Reject Validation'
            }
        )

        self.assertNotEqual(None, attestation_entity)

    def test_validate_medical_record_for_report_for_soft_reject(self):
        """Test app.reporting.controller.validate_medical_record_for_report for a soft reject

        Validate a 200 response.
        Validate after api call reject report is created.
        Validate after api call reject report has validated field set to true.
        Validate after api call Attestation is created for
            medical record of type 'Reject Validation'.
        """
        # reset mock data base
        self.mock_data = resetMockData(self.mongodb_client)
        self.user_auth = get_auth(self.mock_data.qa_admin_user['username'], self.mock_data.qa_admin_user['password'])

        # stage reject report
        staged_soft_rejected_medical_record = self.mock_data.mrs[0]
        medical_record_id = staged_soft_rejected_medical_record['_id']

        # get api path to test
        path = test_const.REPORTING_PATHS['validate_medical_record_for_report'].replace(
            '<medical_record_id>', str(medical_record_id))
        attestation_data = {
            'attestationType': 'Testing',
            'phase': '1',
            'reason': 'IDK',
            'comment': 'just testing'
        }
        resp = requests.put(url=test_const.HOST_SERVER + path,json=attestation_data, headers=self.user_auth)

        # validate 200 response
        self.assertEqual(200, resp.status_code)

        # validate reject report was created and validated is true in DB
        db_reject_report = self.mongodb_client[test_const.COLLECTIONS['reporting_reject']].find_one(
            {'medical_record_id': ObjectId(medical_record_id)})

        self.assertNotEqual(None, db_reject_report)
        self.assertEqual(True, db_reject_report['validated'])

        # validate attestation was created
        attestation_entity = self.mongodb_client[test_const.COLLECTIONS['attestations']].find_one(
            {
                'entity_id': ObjectId(medical_record_id),
                'type': 'Reject Validation'
            }
        )

        self.assertNotEqual(None, attestation_entity)


    @parameterized.expand([
        ('A0221','insert'),
        # ('A021','update'), TODO: NEED TO FIX (unexpected success)
    ])
    @unittest.expectedFailure
    def test_save_encounter_vr_report_update_entry(self, icd_code, upsert_type):
        self.mock_data = resetMockData(self.mongodb_client)
        encounter_id = self.mock_data.encounter_ids[0]
        update = {'status':'Complete','icdCode':icd_code}
        path = test_const.REPORTING_PATHS['put_encounter_icd_report'].replace('<encounter_id>',str(encounter_id))
        resp = requests.put(url=test_const.HOST_SERVER+path,json=update,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        # assert against updated vr report in database
        db_report = self.mongodb_client[test_const.COLLECTIONS['reporting_icd']]\
            .find({'encounter_id': encounter_id, 'icd_code':icd_code})


    @parameterized.expand([
        # ('output'),
        ('reject'),
    ])
    def test_get_batches_for_report(self, report_type):
        # if output report should get reports with statuses of 'complete'
        # if reject report should get reports with statuses of anything by 'new' and 'submitted
        path = test_const.REPORTING_PATHS['get_batches_for_report']
        resp = requests.get(test_const.HOST_SERVER+path,data={'reportType': report_type},headers=self.user_auth)
        resp_batch_ids = [b['Id'] for b in resp.json()['batches']]
        resp_batch_object_ids = [ObjectId(id) for id in resp_batch_ids]
        statuses = self.mongodb_client[test_const.COLLECTIONS['batch_status']].aggregate([
            {'$match':{'batch_id':{'$in':resp_batch_object_ids}}},
            {"$unwind": "$state_history"},
            {"$sort": {"state_history.time_stamp": -1}},
            {"$group": {"_id": "$_id","batch_id": {'$first': '$batch_id'}, 'first_state_history':{'$first': '$state_history'}}},
            {"$lookup":{"from":"workflows",'localField':'first_state_history.state','foreignField':'_id','as':'label'}},
            {'$project':{'status': { '$arrayElemAt': [ "$label.label", 0 ] }}}
        ])
        statuses = [s['status'] for s in statuses]
        if report_type == 'output':
            for status in statuses:
                self.assertEqual(status,'Complete')
        else:
            for status in statuses:
                self.assertTrue(status not in ['New','Submitted'])


    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Reporting API test")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()
