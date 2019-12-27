import unittest
import json
from flask_api import status, request
import encounter.views as views
import encounter.constants as app_constants
import encounter.tests.test_encounter_constants as test_constants


class EncounterTestCase(unittest.TestCase):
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
