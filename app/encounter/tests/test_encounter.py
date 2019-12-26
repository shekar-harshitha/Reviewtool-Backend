import unittest
import json
from bson import ObjectId
from flask_api import status, request
import encounter.views as views
import encounter.constants as app_constants
import encounter.tests.test_encounter_constants as test_constants 
from encounter.tests.test_encounter_data import add_encounter, remove_encounter


class EncounterTestCase(unittest.TestCase):
    def test_update_attestation_invalid_encounter_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_encounter_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_OBJECT_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_invalid_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.ATTESTATIONS: {
                app_constants.DOS: False
            },
            app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID,
            app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID})
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.ATTESTATIONS: {
                app_constants.DOS: False
            },
            app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_OBJECT_ID})
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_invalid_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.ATTESTATIONS: {
                app_constants.DOS: False
            },
            app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_VALID_USER_ID,
            app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID})
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.ATTESTATIONS: {
                app_constants.DOS: False
            },
            app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_VALID_USER_ID,
            app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_OBJECT_ID})
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_valid_request(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.ATTESTATIONS: {
                app_constants.DOS: False
            },
            app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_VALID_USER_ID,
            app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_VALID_STATE_ID})
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class DeleteEncounterTestCase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        patient_id, encounter_id = add_encounter()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id
        cls.encounter_invalid_object_id = str(ObjectId())[:-2]
        cls.encounter_non_existent_object_id = str(ObjectId())

    def test_delete_encounter_non_existent_encounter_id(self):
        response = views.deletion_encounter(self.encounter_non_existent_object_id)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_encounter_invalid_encounter_id(self):
        response = views.deletion_encounter(self.encounter_invalid_object_id)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_encounter_valid_encounter_id(self):
        response = views.deletion_encounter(self.encounter_object_id)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        remove_encounter(cls.patient_object_id, cls.encounter_object_id)

