import unittest
from flask_api import status, request
from bson import ObjectId
import json

import constants as microservice_constants
import icd.constants as app_constants
import icd.views as views
from icd.tests.icd_test_data import populate_encounters


class TestGetIcd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):  # use setUpClass instead?
        encounter_ids = populate_encounters()
        cls.encounter_object_id = encounter_ids[0]

    def test_get_icd_success(self):
        raw_response = views.get_icd_codes(self.encounter_object_id)
        response_data = json.loads(raw_response[0].get_data())
        response_code = raw_response[1]
        self.assertTrue(response_data[microservice_constants.ENCOUNTER_ID], str(self.encounter_object_id))
        self.assertTrue(response_code, status.HTTP_200_OK)
        its_object = True
        for icd in response_data[app_constants.ICDS]:
            if not ObjectId(icd[microservice_constants.ICD_ID]):
                its_object = False
        self.assertEquals(its_object, True)

    def test_get_icd_failure_404(self):
        raw_response = views.get_icd_codes(str(ObjectId()))
        response_code = raw_response[1]
        self.assertEquals(response_code, 404)

    def test_get_icd_failure_400(self):
        raw_response = views.get_icd_codes(str(ObjectId())[:-2])
        response_code = raw_response[1]
        self.assertEquals(response_code, 400)


class TestAddIcd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):  # use setUpClass instead?
        encounter_ids = populate_encounters()
        cls.encounter_object_id = encounter_ids[0]

    def test_add_icd_success(self):
        request_object = request.Request
        request_object.data = json.dumps(app_constants.ADD_ICD_TEST_PAYLOAD)
        raw_response = views.add_icd_codes(self.encounter_object_id, request_object)
        response_data = json.loads(raw_response[0].get_data())
        response_code = raw_response[1]
        self.assertTrue(ObjectId(response_data[microservice_constants.ICD_ID]), True)
        self.assertTrue(response_code, status.HTTP_200_OK)

    def test_add_icd_failure_404(self):
        request_object = request.Request
        request_object.data = json.dumps(app_constants.ADD_ICD_TEST_PAYLOAD)
        raw_response = views.add_icd_codes(str(ObjectId()), request_object)
        response_code = raw_response[1]
        self.assertEquals(response_code, status.HTTP_404_NOT_FOUND)

    def test_add_icd_failure_400(self):
        request_object = request.Request
        request_object.data = json.dumps(app_constants.ADD_ICD_TEST_PAYLOAD)
        raw_response = views.add_icd_codes(self.encounter_object_id[:-2], request_object)
        response_code = raw_response[1]
        self.assertEquals(response_code, status.HTTP_400_BAD_REQUEST)


class TestDeleteIcd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):  # use setUpClass instead?
        encounter_ids = populate_encounters()
        cls.encounter_object_id = encounter_ids[0]

    def test_delete_icd_success(self):
        request_object = request.Request
        request_object.data = json.dumps(app_constants.ADD_ICD_TEST_PAYLOAD)
        raw_response_add = views.add_icd_codes(self.encounter_object_id, request_object)
        response_data_add = json.loads(raw_response_add[0].get_data())
        icd_object_id = response_data_add[microservice_constants.ICD_ID]

        raw_response_delete = views.delete_icd_code(
            self.encounter_object_id,
            icd_object_id
        )
        response_code_delete = raw_response_delete[1]

        self.assertEquals(response_code_delete, status.HTTP_200_OK)

    def test_delete_icd_failure_404(self):
        raw_response = views.delete_icd_code(
            self.encounter_object_id,
            str(ObjectId())
        )
        response_code = raw_response[1]

        self.assertEquals(response_code, status.HTTP_404_NOT_FOUND)

    def test_get_icd_failure_400(self):
        raw_response = views.delete_icd_code(
            self.encounter_object_id,
            str(ObjectId())[:-2]
        )
        response_code = raw_response[1]

        self.assertEquals(response_code, status.HTTP_400_BAD_REQUEST)

