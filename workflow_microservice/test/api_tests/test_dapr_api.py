import os
import unittest
import requests
import test.constants as test_const
from config import Config
from test.test_helper import (
    get_mongodb_client,
    set_logger,
)
from test.setup_mock_data import (
    MockMetaData,
    setupMockData,
    tearDownMockData,
)

from bson import ObjectId


class TestDAPRApi(unittest.TestCase):

    log = set_logger("DAPR API Tests")

    sut_config = Config()
    user_auth = None
    mongodb_client = get_mongodb_client()
    mock_data = MockMetaData()

    @classmethod
    def setUpClass(cls):
        cls.log.info("Setting up Attestation API test")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.dapr_auth = {
            "dapr-api-token": os.getenv('DAPR_CALLS_API_TOKEN')
        }

    def test_dapr_save_batch_document(self):
        """
        Arrange:
            N/A
        Act:
            calling save batch document
        Assert:
            assert 200 response.
        """
        # arrange
        # act

        mock_request = {
            "year": 2019,
            "plan": "MA",
            "provider": "iQuarticQualityAssuranceCustomer",
            "customer": "iQuarticQualityAssurance",
            "type": 'hcc',
            "priority": 'low',
        }
        path = test_const.DAPR_PATHS['save_batch']
        resp = requests.post(
            url=test_const.HOST_SERVER+path,
            json=mock_request,
            headers=self.dapr_auth)
        self.assertEqual(201, resp.status_code)

        response = resp.json()

        self.assertEqual(response['customer'], mock_request['customer'])
        self.assertEqual(response['plan'], mock_request['plan'])

    def test_dapr_update_batch_by_batchid(self):
        """
        Arrange:
        Act:
            calling update batch document
        Assert:
            assert 200 response.
        """
        # arrange
        mock_batch = self.mock_data.batch

        # act
        mock_request = {
            "priority": "low",
            "metadata": {
                "totalPdf": 13,
                "totalPage": 44,
                "meanPage": 3.3846153846153846,
                "minPage": 1,
                "maxPage": 23,
                "detail": {
                    # Intentionally left blank.
                }
            }
        }
        path = test_const.DAPR_PATHS['update_batch'].replace("<batch_id>", str(mock_batch["_id"]))
        resp = requests.put(
            url=test_const.HOST_SERVER + path,
            json=mock_request,
            headers=self.dapr_auth)
        self.assertEqual(200, resp.status_code)

    def test_dapr_update_batch_status(self):
        """
        Arrange:
        Act:
            calling update batch status
        Assert:
            assert 200 response.
        """
        # arrange
        mock_batch = self.mock_data.batch
        in_progress_status_id = str(
            self.mongodb_client["workflows"].find_one({"label": "Complete"})["_id"])

        # act
        mock_request = {
            "workflowId": in_progress_status_id,
            "entityId": str(mock_batch["_id"])
        }
        path = test_const.DAPR_PATHS['update_batch_status']
        resp = requests.put(
            url=test_const.HOST_SERVER + path,
            json=mock_request,
            headers=self.dapr_auth)
        self.assertEqual(200, resp.status_code)

    def test_dapr_get_batch_status(self):
        """
        Arrange:
        Act:
            calling get batch status
        Assert:
            assert 200 response.
        """
        # arrange
        mock_batch = self.mock_data.batch

        # act
        path = test_const.DAPR_PATHS['get_batch_status'].replace(
            "<batch_id>",
            str(mock_batch["_id"]))
        resp = requests.get(
            url=test_const.HOST_SERVER + path,
            headers=self.dapr_auth)
        self.assertEqual(200, resp.status_code)

    def test_dapr_save_medical_record(self):
        """
        Arrange:
        Act:
            calling save medical record
        Assert:
            assert 200 response.
        """
        # arrange
        mock_batch = self.mock_data.batch
        mock_mr = self.mock_data.mrs[0]
        mock_request = {
            "batchId": str(mock_batch["_id"]),
            "s3Url": 'TEST',
            "fileName": mock_mr["file_name"],
            "totalPages": mock_mr["total_pages"],
        }

        # act
        path = test_const.DAPR_PATHS['save_medical_record']
        resp = requests.post(
            url=test_const.HOST_SERVER + path,
            json=mock_request,
            headers=self.dapr_auth)
        self.assertEqual(201, resp.status_code)
        response = resp.json()
        self.assertEqual(str(mock_batch["_id"]), response["batchId"])
        self.assertEqual(mock_mr["file_name"], response["fileName"])
        self.assertEqual(mock_mr["total_pages"], response["totalPages"])

    def test_dapr_update_medical_record(self):
        """
        Update medical records reject status.

        Arrange:
        Act:
            calling update medical record
        Assert:
            assert 200 response.
            assert record is reject status
            assert error is present
        """
        # arrange
        mock_mr = self.mock_data.mrs[0]
        mr_id = str(mock_mr["_id"])
        mock_request = {
            "priority": "high",
            "reject": True,
            "error": {
                "errorPages": "10",
                "totalPages": 10,
                "rationale": 'something went wrong',
                "errorRatio": 10.1
            },
        }

        # act
        path = test_const.DAPR_PATHS['update_medical_record'].replace("<medical_record_id>", mr_id)
        resp = requests.put(
            url=test_const.HOST_SERVER + path,
            json=mock_request,
            headers=self.dapr_auth)
        #  validate 200 status code
        self.assertEqual(200, resp.status_code)
        response = resp.json()

        # validate correct id return
        self.assertEqual(mr_id, response["Id"])

        # validate status is rejected
        reject_status_id = str(
            self.mongodb_client["workflows"].find_one({"label": "Rejected"})["_id"])
        updated_mr = self.mongodb_client["patients"].find_one({"_id": ObjectId(mr_id)})

        self.assertEqual(reject_status_id, str(updated_mr["state_id"]))

        # validate error rationale was added
        self.assertEqual(mock_request["error"]["rationale"], updated_mr["error"]["rationale"])

    def test_dapr_create_ocr_page(self):
        """
        Create OCR page for Medical Record

        Arrange:
        Act:
            calling save ocr page
        Assert:
            assert 201 response.
            assert ocr page is linked to MR
        """
        # arrange
        mock_mr = self.mock_data.mrs[0]
        mock_ocr = self.mock_data.ocrs[0]
        mr_id = str(mock_mr["_id"])
        mock_request = {
            "content": mock_ocr["content"],
            "medicalRecordId": mr_id,
            "pageNumber": 1,
        }

        # act
        path = test_const.DAPR_PATHS['save_ocr']
        resp = requests.post(
            url=test_const.HOST_SERVER + path,
            json=mock_request,
            headers=self.dapr_auth)
        #  validate 201 status code
        self.assertEqual(201, resp.status_code)
        response = resp.json()

        # validate ocr response is linked to medical record
        self.assertEqual(mr_id, response["medicalRecordId"])

    def test_dapr_create_encounter(self):
        """
        create encounter

        Arrange:
        Act:
            calling save encounter
        Assert:
            assert 201 response.
            assert medicalRecordId linked to encounter.
        """
        # arrange
        mock_mr = self.mock_data.mrs[0]
        mock_ocr = self.mock_data.ocrs[0]
        mr_id = str(mock_mr["_id"])
        mock_request = {
            "medicalRecordId": mr_id,
            "confidenceScore": 0.123,
            "vrRecognitionLabels": [
                {
                    "labelName": "Encounter_Start",
                    "locations": [
                        {
                            "pageId": str(mock_ocr["_id"]),
                            "startIdx": 0,
                            "endIdx": 2,
                            "value": "proof value"
                        }
                     ],
                },
                {
                    "labelName": "Encounter_End",
                    "locations": [
                        {
                            "pageId": str(mock_ocr["_id"]),
                            "startIdx": 4,
                            "endIdx": 8,
                            "value": "proof value"
                        }
                    ],
                }
            ],
        }

        # act
        path = test_const.DAPR_PATHS['save_encounter']
        resp = requests.post(
            url=test_const.HOST_SERVER + path,
            json=mock_request,
            headers=self.dapr_auth)
        #  validate 201 status code
        self.assertEqual(201, resp.status_code)
        response = resp.json()

        # validate encounter response is linked to medical record
        self.assertEqual(mr_id, response["medicalRecordId"])

    def test_dapr_invoke_icd_extraction(self):
        """
        kick off icd extraction

        Arrange:
        Act:
            calling invoke icd extraction
        Assert:
            assert 201 response.
        """
        # arrange
        mock_mr = self.mock_data.mrs[0]
        mr_id = str(mock_mr["_id"])

        # act
        path = test_const.DAPR_PATHS['encounter_icd_extraction'].replace("<medical_record_id>", mr_id)
        resp = requests.put(
            url=test_const.HOST_SERVER + path,
            headers=self.dapr_auth)
        #  validate 200 status code
        self.assertEqual(200, resp.status_code)

    @unittest.skip('NEED TO FIX')
    def test_dapr_get_labels(self):
        """
        Get 27 static VR labels.

        Arrange:
        Act:
            calling get vr labels.
        Assert:
            assert 200 response.
            assert 27 labels.
        """
        # arrange
        # act
        path = test_const.DAPR_PATHS['get_vr_labels']
        resp = requests.get(
            url=test_const.HOST_SERVER + path,
            headers=self.dapr_auth)
        #  validate 200 status code
        self.assertEqual(200, resp.status_code)
        labels = resp.json()["labels"]
        self.assertEqual(27, len(labels))

    def test_dapr_get_ocr_page_by_encounter_id_request(self):
        """
        get OCR pages for encounter.

        Arrange:
        Act:
            calling get ocr pages for encounter id.
        Assert:
            assert 200 response.
            assert page is associated to same medicalRecord
        """
        # arrange
        mock_encounter = self.mock_data.encounters[0]

        # act
        path = test_const.DAPR_PATHS['get_encounter_ocr_pages'].replace(
            '<encounter_id>',
            str(mock_encounter["_id"])
        )
        resp = requests.get(
            url=test_const.HOST_SERVER + path,
            headers=self.dapr_auth)
        #  validate 200 status code
        self.assertEqual(200, resp.status_code)
        first_page = resp.json()["pages"][0]
        self.assertEqual(str(mock_encounter["medical_record_id"]), first_page["medicalRecordId"])

    def test_get_icd_label_meta_data_request(self):
        """
        Get single icd label

        Arrange:
        Act:
            calling get icd label.
        Assert:
            assert 200 response.
        """
        # arrange
        mock_request = {
            "plan": "Commercial",
            "year": "2019",
            "icdCode": "E119"
        }
        # act
        path = test_const.DAPR_PATHS['get_icd_label']
        resp = requests.post(
            url=test_const.HOST_SERVER + path,
            json=mock_request,
            headers=self.dapr_auth
        )
        #  validate 200 status code
        self.assertEqual(200, resp.status_code)

    def test_add_icd_labels_to_encounter(self):
        """
        add icd label to encounter

        Arrange:
        Act:
            calling add icd label.
        Assert:
            assert 200 response.
        """
        # arrange
        e119_label_id = str(
            self.mongodb_client["commercialModelMapping"].find_one({"icd_code": "E119"})["_id"])
        mock_encounter = self.mock_data.encounters[0]
        mock_ocr = self.mock_data.ocrs[0]
        mock_request = {
            "service": "icd",
            "labels": [
                {
                    "labelId": e119_label_id,
                    "locations": [
                        {
                            "pageId": str(mock_ocr["_id"]),
                            "startIdx": 0,
                            "endIdx": 2,
                            "value": "proof value"
                        }
                    ],
                },
            ]
        }
        # act
        path = test_const.DAPR_PATHS['add_icd_label_to_encounter'].replace(
            '<encounter_id>', str(mock_encounter["_id"]))
        resp = requests.put(
            url=test_const.HOST_SERVER + path,
            json=mock_request,
            headers=self.dapr_auth)
        #  validate 200 status code
        self.assertEqual(200, resp.status_code)

    def test_dapr_update_medical_record_status(self):
        """
        update medical record status

        Arrange:
        Act:
            calling update medical record status.
        Assert:
            assert 200 response.
        """
        # arrange
        in_progress_status_id = str(
            self.mongodb_client["workflows"].find_one({"label": "Waiting for VR Validation"})["_id"])
        mock_mr = self.mock_data.mrs[0]
        mock_request = {
            "entityId": str(mock_mr["_id"]),
        }
        # act
        path = test_const.DAPR_PATHS['update_mr_status'].replace(
            '<workflow_status_id>', in_progress_status_id)
        resp = requests.put(
            url=test_const.HOST_SERVER + path,
            json=mock_request,
            headers=self.dapr_auth)
        #  validate 200 status code
        self.assertEqual(200, resp.status_code)

    def test_dapr_get_workflow_id_for_label(self):
        """
        get workflow label

        Arrange:
        Act:
            calling get workflow label.
        Assert:
            assert 200 response.
        """
        # arrange
        label_name = 'New'
        # act
        path = test_const.DAPR_PATHS['get_workflow_status'].replace(
            '<label>', label_name)
        resp = requests.get(
            url=test_const.HOST_SERVER + path,
            headers=self.dapr_auth)
        #  validate 200 status code
        self.assertEqual(200, resp.status_code)

    def test_dapr_get_encounter_boundaries_by_id_request(self):
        """
        Get encounter boundaries by id

        Arrange:
        Act:
            calling Get encounter boundaries by id
        Assert:
            assert 200 response.
        """
        # arrange
        mock_encounter = self.mock_data.encounters[0]
        # act
        path = test_const.DAPR_PATHS['get_encounter_boundries'].replace(
            '<encounter_id>', str(mock_encounter["_id"]))
        resp = requests.get(
            url=test_const.HOST_SERVER + path,
            headers=self.dapr_auth)
        #  validate 200 status code
        self.assertEqual(200, resp.status_code)

    @classmethod
    def tearDownClass(cls):
        cls.log.info("Tearing down Attestation API test")
        tearDownMockData(cls.mongodb_client)


if __name__ == '__main__':
    unittest.main()
