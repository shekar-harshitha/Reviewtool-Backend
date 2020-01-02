import unittest
import json
from bson import ObjectId
from flask_api import status, request

import icd.views as views
import icd.constants as app_constants
import icd.tests.test_icd_constants as test_constants
import constants as microservice_constants
from icd.tests.test_icd_data import add_patient_encounter_icd, remove_patient_encounter_icd


class TestGetIcd(unittest.TestCase):
    encounter_object_id = None
    patient_object_id = None

    @classmethod
    def setUpClass(cls):
        patient_id, encounter_id, icd_id = add_patient_encounter_icd()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id
        cls.icd_object_id = icd_id

    def test_get_icd_success(self):
        raw_response = views.get_icd_codes(self.encounter_object_id)
        response_data = json.loads(raw_response[0].get_data())
        response_code = raw_response[1]
        self.assertEqual(response_data[microservice_constants.ENCOUNTER_ID], str(self.encounter_object_id))
        self.assertEqual(response_code, status.HTTP_200_OK)
        its_object = True
        for icd in response_data[app_constants.ICDS]:
            if not views.object_id_validation(icd[microservice_constants.ICD_ID]):
                its_object = False
        self.assertEquals(its_object, True)

    def test_get_icd_failure_non_existent_encounterId(self):
        raw_response = views.get_icd_codes(
            str(ObjectId())
        )
        response_code = raw_response[1]
        self.assertEquals(response_code, 404)

    def test_get_icd_failure_invalid_encounterId(self):
        raw_response = views.get_icd_codes(
            str(ObjectId())[:-2]
        )
        response_code = raw_response[1]
        self.assertEquals(response_code, 400)

    @classmethod
    def tearDownClass(cls):
        remove_patient_encounter_icd(cls.patient_object_id, cls.encounter_object_id)


class TestAddIcd(unittest.TestCase):
    encounter_object_id = None
    patient_object_id = None

    @classmethod
    def setUpClass(cls):
        patient_id, encounter_id, icd_id = add_patient_encounter_icd()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id
        cls.icd_object_id = icd_id

    def test_add_icd_success(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.ADD_ICD_TEST_PAYLOAD)
        raw_response = views.add_icd_codes(self.encounter_object_id, request_object)
        response_data = json.loads(raw_response[0].get_data())
        response_code = raw_response[1]

        self.assertEqual(views.object_id_validation(response_data[microservice_constants.ICD_ID]), True)
        self.assertEqual(response_code, status.HTTP_200_OK)

    def test_add_icd_failure_non_existent_encounterId(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.ADD_ICD_TEST_PAYLOAD)
        raw_response = views.add_icd_codes(
            str(ObjectId()),
            request_object
        )
        response_code = raw_response[1]
        self.assertEquals(response_code, status.HTTP_404_NOT_FOUND)

    def test_add_icd_failure_invalid_encounterId(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.ADD_ICD_TEST_PAYLOAD)
        raw_response = views.add_icd_codes(
            self.encounter_object_id[:-2],
            request_object
        )
        response_code = raw_response[1]
        self.assertEqual(response_code, status.HTTP_400_BAD_REQUEST)

    def test_add_icd_invalid_payload(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.INVALID_ICD_TEST_PAYLOAD)

        raw_response_update = views.add_icd_codes(
            self.encounter_object_id,
            request_object
        )
        response_update_code = raw_response_update[1]
        self.assertEqual(response_update_code, status.HTTP_400_BAD_REQUEST)

    @classmethod
    def tearDownClass(cls):
        remove_patient_encounter_icd(cls.patient_object_id, cls.encounter_object_id)


class TestDeleteIcd(unittest.TestCase):
    encounter_object_id = None
    patient_object_id = None

    @classmethod
    def setUpClass(cls):
        patient_id, encounter_id, icd_id = add_patient_encounter_icd()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id
        cls.icd_object_id = icd_id

    def test_delete_icd_success(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.ADD_ICD_TEST_PAYLOAD)

        raw_response_delete = views.delete_icd_code(
            self.encounter_object_id,
            self.icd_object_id
        )
        response_code_delete = raw_response_delete[1]

        self.assertEqual(response_code_delete, status.HTTP_200_OK)

    def test_delete_icd_failure_non_existent_encounterId(self):
        raw_response = views.delete_icd_code(
            str(ObjectId()),
            self.icd_object_id,
        )
        response_code = raw_response[1]

        self.assertEqual(response_code, status.HTTP_404_NOT_FOUND)

    def test_delete_icd_failure_non_existent_icdId(self):
        raw_response = views.delete_icd_code(
            self.encounter_object_id,
            str(ObjectId())
        )
        response_code = raw_response[1]

        self.assertEqual(response_code, status.HTTP_404_NOT_FOUND)

    def test_get_icd_failure_invalid_encounterId(self):
        raw_response = views.delete_icd_code(
            str(ObjectId())[:-2],
            self.icd_object_id,
        )
        response_code = raw_response[1]

        self.assertEqual(response_code, status.HTTP_400_BAD_REQUEST)

    def test_get_icd_failure_invalid_icdId(self):
        raw_response = views.delete_icd_code(
            self.encounter_object_id,
            str(ObjectId())[:-2]
        )
        response_code = raw_response[1]

        self.assertEqual(response_code, status.HTTP_400_BAD_REQUEST)

    @classmethod
    def tearDownClass(cls):
        remove_patient_encounter_icd(cls.patient_object_id, cls.encounter_object_id)


class TestUpdateIcd(unittest.TestCase):
    encounter_object_id = None
    patient_object_id = None

    @classmethod
    def setUpClass(cls):
        patient_id, encounter_id, icd_id = add_patient_encounter_icd()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id
        cls.icd_object_id = icd_id

    def test_update_icd_success(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.UPDATE_ICD_TEST_PAYLOAD)
        raw_response_update = views.update_icd_code(
            self.encounter_object_id,
            self.icd_object_id,
            request_object
        )

        response_update_data = json.loads(raw_response_update[0].get_data())
        response_update_code = raw_response_update[1]
        self.assertEqual(views.object_id_validation(response_update_data[microservice_constants.ICD_ID]), True)
        self.assertEqual(response_update_code, status.HTTP_200_OK)

    def test_update_icd_non_existent_encounterId(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.UPDATE_ICD_TEST_PAYLOAD)
        raw_response_update = views.update_icd_code(
            str(ObjectId()),
            self.icd_object_id,
            request_object
        )
        response_update_code = raw_response_update[1]
        self.assertEqual(response_update_code, status.HTTP_404_NOT_FOUND)

    def test_update_icd_non_existent_icdId(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.UPDATE_ICD_TEST_PAYLOAD)
        raw_response_update = views.update_icd_code(
            self.encounter_object_id,
            str(ObjectId()),
            request_object
        )
        response_update_code = raw_response_update[1]
        self.assertEqual(response_update_code, status.HTTP_404_NOT_FOUND)

    def test_update_icd_invalid_encounterId(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.UPDATE_ICD_TEST_PAYLOAD)
        raw_response_update = views.update_icd_code(
            str(ObjectId())[:-2],
            self.icd_object_id,
            request_object
        )

        response_update_code = raw_response_update[1]
        self.assertEqual(response_update_code, status.HTTP_400_BAD_REQUEST)

    def test_update_icd_invalid_icdId(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.UPDATE_ICD_TEST_PAYLOAD)
        raw_response_update = views.update_icd_code(
            self.encounter_object_id,
            str(ObjectId())[:-2],
            request_object
        )

        response_update_code = raw_response_update[1]
        self.assertEqual(response_update_code, status.HTTP_400_BAD_REQUEST)

    def test_update_icd_invalid_payload(self):
        request_object = request.Request
        request_object.data = json.dumps(test_constants.INVALID_ICD_TEST_PAYLOAD)

        raw_response_update = views.update_icd_code(
            self.encounter_object_id,
            self.icd_object_id,
            request_object
        )

        response_update_code = raw_response_update[1]
        self.assertEqual(response_update_code, status.HTTP_400_BAD_REQUEST)

    @classmethod
    def tearDownClass(cls):
        remove_patient_encounter_icd(cls.patient_object_id, cls.encounter_object_id)


class IcdTestCase(unittest.TestCase):
    def test_update_icd_code_status_invalid_encounter_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_icd_code_status_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID,
            test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_icd_code_status_non_existent_encounter_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_icd_code_status_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_ENCOUNTER_ID,
            test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_ENCOUNTER_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_icd_code_status_invalid_icd_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_icd_code_status_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID,
            test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_icd_code_status_non_existent_icd_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_icd_code_status_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID,
            test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_ENCOUNTER_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_icd_code_status_invalid_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID})
        response = views.update_icd_code_status_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ICD_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_icd_code_status_non_existent_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_ENCOUNTER_ID})
        response = views.update_icd_code_status_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ICD_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    def test_update_icd_code_status_valid_request(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_VALID_STATE_ID})
        response = views.update_icd_code_status_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ICD_ID)
        self.assertEqual(response[1], status.HTTP_200_OK)


if __name__ == '__main__':
    unittest.main()
