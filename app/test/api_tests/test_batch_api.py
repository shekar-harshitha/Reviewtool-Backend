import unittest
from logger import BaseLogger
import requests
import test.constants as test_const
import test.test_data as test_data
from config import Config
from test.test_helper import (
    get_mongodb_client,
    get_auth,
)
from test.setup_mock_data import (
    MockMetaData,
    setupMockData,
    tearDownMockData
)
from v2.batch.service import generate_batch_name


class TestBatchApi(unittest.TestCase):

    log = BaseLogger("Batch API Tests")
    batch_collection = test_const.COLLECTIONS['batches']
    mr_collection = test_const.COLLECTIONS['medical_records']
    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication api test")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.user_auth = get_auth(cls.mock_data.qa_admin_user['username'],cls.mock_data.qa_admin_user['password'])


    def test_get_batches_happy(self):
        resp = requests.get(url=test_const.HOST_SERVER+test_const.BATCH_PATHS['get_batches'],headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        # assert that we are getting all batches from mongodb
        self.assertEqual(self.mongodb_client[self.batch_collection].count(), len(resp.json()['batches']))


    def test_get_batch_by_id(self):
        expected_batch = self.mock_data.batch
        get_batch_path = test_const.BATCH_PATHS['get_batch'].replace('<batch_id>', str(self.mock_data.batch_id))
        resp = requests.get(url=test_const.HOST_SERVER + get_batch_path, headers=self.user_auth)
        self.assertEqual(200, resp.status_code)
        # assert that we are getting all batches from mongodb
        resp_batch = resp.json()['batches'][0]
        self.assertEqual(resp_batch['batchName'], expected_batch['batch_name'])
        self.assertEqual(resp_batch['customer'], expected_batch['customer'])
        self.assertEqual(resp_batch['plan'], expected_batch['plan'])
        self.assertEqual(resp_batch['provider'], expected_batch['provider'])
        self.assertEqual(resp_batch['year'], expected_batch['year'])
        actual_mr_ids = resp_batch['medicalRecords']
        actual_mr_ids.sort()
        expected_mr_ids = [str(id) for id in self.mock_data.mr_ids]
        expected_mr_ids.sort()
        self.assertListEqual(actual_mr_ids,expected_mr_ids)


    def test_add_batch(self):
        inserted_batch = test_data.sample_insert_batch
        resp = requests.post(url=test_const.HOST_SERVER+test_const.BATCH_PATHS['create_batch'],
            json=inserted_batch,headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        added_batch = self.mongodb_client[self.batch_collection].find_one({'customer':inserted_batch['customer']})
        # test derived batch_name
        expected_batch_name = generate_batch_name(
            customer=added_batch['customer'],
            plan=added_batch['plan'],
            provider=added_batch['provider'],
            year=added_batch['year'],
            priority=added_batch['priority'],
            time_stamp=added_batch['time_stamp'],
        )
        self.assertEqual(expected_batch_name, added_batch['batch_name'])


    def test_batch_update_happy(self):
        update = {"priority":"Very High","metadata":{"totalPdf":2,"totalPage":3}}
        batch_update_path = test_const.BATCH_PATHS['update_batch'].replace('<batch_id>', str(self.mock_data.batch_id))
        resp = requests.put(url=test_const.HOST_SERVER + batch_update_path,json=update, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        updated_batch = self.mongodb_client[self.batch_collection].find_one({'_id':self.mock_data.batch_id})
        self.assertEqual(updated_batch['priority'],update['priority'])
        self.assertEqual(updated_batch['metadata']['total_page'],update['metadata']['totalPage'])
        self.assertEqual(updated_batch['metadata']['total_pdf'],update['metadata']['totalPdf'])


    def test_batch_update_invalid_update(self):
        update = {"plan":"Government"}
        batch_update_path = test_const.BATCH_PATHS['update_batch'].replace('<batch_id>', str(self.mock_data.batch_id))
        resp = requests.put(url=test_const.HOST_SERVER + batch_update_path,json=update, headers=self.user_auth)
        self.assertEqual(400,resp.status_code)


    def test_get_medical_records_by_batch_id(self):
        path = test_const.BATCH_PATHS['get_batch_medical_records'].replace('<batch_id>', str(self.mock_data.batch_id))
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        actual_mr_ids = [mr['Id'] for mr in resp.json()['medicalRecords']]
        actual_mr_ids.sort()
        expected_mr_ids = [str(id) for id in self.mock_data.mr_ids]
        expected_mr_ids.sort()
        self.assertListEqual(actual_mr_ids,expected_mr_ids)


    @unittest.expectedFailure
    def test_get_batches_by_workflow_id(self):
        workflow_id = str(self.mongodb_client[test_const.COLLECTIONS['workflows']].find_one({'label':'New'})['_id'])
        path = test_const.BATCH_PATHS['get_batches_by_workflow'].replace('<workflow_id>',workflow_id)
        print(path)
        resp = requests.get(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        # TODO method seems to be failing, must check with developer


    def test_generate_batch_report(self):
        path = test_const.BATCH_PATHS['generate_batch_report'].replace('<batch_id>', str(self.mock_data.batch_id))
        resp = requests.post(url=test_const.HOST_SERVER + path, headers=self.user_auth)
        self.assertEqual(200,resp.status_code)
        expected_header = ["File Name", "Page Count","Patient Name", "PtN Page", "Patient DOB", "PD Page", "Provider Name",
            "PrN Page", "Provider Credential", "Pr Cred Page", "Provider Signature", "PrSig Page", "Date of Service",
            "DOS Page", "HCC Found Y/N", "ICD Dx Code", "ICD Page", "HHS CC Category"]
        report_response = resp.text
        report_header = report_response.splitlines()[0]
        self.assertEqual(report_header,','.join(expected_header))
        # assert at least one record
        self.assertEqual(len(report_response.splitlines()),3)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication api test")
        # remove test data
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()