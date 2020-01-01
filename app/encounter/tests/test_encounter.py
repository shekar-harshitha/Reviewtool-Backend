# flake8: noqa
import json
from bson import ObjectId
from flask_api import status, request
import encounter.views as views
import unittest

from flask import request
from flask_api import status
from bson import ObjectId
from encounter.views import get_patient_encounters
from encounter.models import get_provider_information
import encounter.constants as app_constants
import encounter.tests.test_encounter_constants as test_constants 
from encounter.tests.test_encounter_data import add_encounter, remove_encounter
import encounter.tests.test_encounter_constants as test_constants

from app.encounter import views


class EncounterTestCase(unittest.TestCase):
    def test_invalid_patient_id(self):
        response = get_patient_encounters(
            test_constants.TEST_GET_ENCOUNTER_INVALID_PATIENT_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_existent_patient_id(self):
        response = get_patient_encounters(
            test_constants.TEST_GET_ENCOUNTER_NON_EXISTENT_PATIENT_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_valid_patient_id(self):
        response = get_patient_encounters(
            test_constants.TEST_GET_ENCOUNTER_VALID_PATIENT_ID)
        self.assertEqual(response[1], 200)

    def test_get_provider_information(self):
        response = get_provider_information(
            ObjectId(test_constants.TEST_GET_ENCOUNTER_VALID_PATIENT_ID))

        self.assertIn(app_constants.PROVIDER, response)

    def test_get_patient_information_encounter_only(self):
        response = get_provider_information(
            ObjectId(test_constants.TEST_GET_ENCOUNTER_VALID_PATIENT_ID_NO_PROVIDER))
        self.assertNotIn(app_constants.PROVIDER, response)

    def test_multiple_encounters(self):
        response = get_patient_encounters(
            ObjectId(test_constants.TEST_GET_ENCOUNTER_VALID_PATIENT_ID_ENCOUNTERS))
        self.assertGreater(len(response[0].get_json()), 0)

    def test_zero_encounters(self):
        response = get_patient_encounters(
            ObjectId(test_constants.TEST_GET_ENCOUNTER_VALID_PATIENT_ID_NO_ENCOUNTERS))
        self.assertEqual(len(response[0].get_json()), 0)

    def test_update_attestation_invalid_encounter_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_attestation_view(
            test_request, test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_encounter_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_attestation_view(
            test_request, test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_OBJECT_ID
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_invalid_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.ATTESTATIONS: {app_constants.DOS: False},
                app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID,
                app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID,
            }
        )
        response = views.update_attestation_view(
            test_request, test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.ATTESTATIONS: {app_constants.DOS: False},
                app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_OBJECT_ID,
            }
        )
        response = views.update_attestation_view(
            test_request, test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_invalid_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.ATTESTATIONS: {app_constants.DOS: False},
                app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_VALID_USER_ID,
                app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID,
            }
        )
        response = views.update_attestation_view(
            test_request, test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.ATTESTATIONS: {app_constants.DOS: False},
                app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_VALID_USER_ID,
                app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_OBJECT_ID,
            }
        )
        response = views.update_attestation_view(
            test_request, test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_valid_request(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.ATTESTATIONS: {app_constants.DOS: False},
                app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_VALID_USER_ID,
                app_constants.STATUS: test_constants.TEST_GET_ATTESTATIONS_VALID_STATE_ID,
            }
        )
        response = views.update_attestation_view(
            test_request, test_constants.TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_last_dos_number(self):
        response = views.get_last_dos_boundary(test_constants.PATIENT_OBJECT_ID)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_add_encounter_from_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.DOS: test_constants.TEST_ENCOUNTER_DOS,
                app_constants.DOB: test_constants.TEST_ENCOUNTER_DOB,
                app_constants.PROVIDER: test_constants.TEST_ENCOUNTER_PROVIDER,
                app_constants.PATIENT_NAME: test_constants.TEST_ENCOUNTER_PATIENT_NAME,
            }
        )
        response = views.initialize_encounter_finalreviewtool(
            test_request, test_constants.PATIENT_OBJECT_ID
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_encounter_from_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.DOS: test_constants.TEST_ENCOUNTER_DOS,
                app_constants.DOB: test_constants.TEST_ENCOUNTER_DOB,
                app_constants.PROVIDER: test_constants.TEST_ENCOUNTER_PROVIDER,
                app_constants.PATIENT_NAME: test_constants.TEST_ENCOUNTER_PATIENT_NAME,
            }
        )
        response = views.update_encounter_finalreviewtool(
            test_request, test_constants.ENCOUNTER_OBJECT_ID
        )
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


