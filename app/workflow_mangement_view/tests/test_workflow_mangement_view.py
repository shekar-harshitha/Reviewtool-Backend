# flake8: noqa
import unittest
import json
from flask_api import status, request
from workflow_mangement_view.views import get_all_medical_charts
import workflow_mangement_view.views as views
import workflow_mangement_view.constants as app_constants
import workflow_mangement_view.tests.test_workflow_mangement_view_constants as test_constants 



class WorkFlowMangementViewTestCase(unittest.TestCase):
    def test_get_all_medical_charts(self):
        response  = get_all_medical_charts(None)
        self.assertEqual(response[1], status.HTTP_200_OK)
    def test_update_attestation_invalid_patient_id(self):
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
        test_request.data = json.dumps({app_constants.ATTESTOR: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID,
            app_constants.ATTESTATION_STATE: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID})
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_PATIENT_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.ATTESTOR: test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_OBJECT_ID,
            app_constants.ATTESTATION_STATE: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID})
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_PATIENT_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_invalid_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.ATTESTOR: test_constants.TEST_GET_ATTESTATIONS_VALID_USER_ID,
            app_constants.ATTESTATION_STATE: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID})
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_PATIENT_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.ATTESTOR: test_constants.TEST_GET_ATTESTATIONS_VALID_USER_ID,
            app_constants.ATTESTATION_STATE: test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_OBJECT_ID})
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_PATIENT_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_valid_request(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.ATTESTOR: test_constants.TEST_GET_ATTESTATIONS_VALID_USER_ID,
            app_constants.ATTESTATION_STATE: test_constants.TEST_GET_ATTESTATIONS_VALID_STATE_ID})
        response = views.update_attestation_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_PATIENT_ID)
        self.assertEqual(response[1], status.HTTP_200_OK)

    def test_update_time_to_review_invalid_patient_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_time_to_review_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_time_to_review_non_existent_patient_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_time_to_review_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_OBJECT_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_time_to_review_invalid_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID,
            app_constants.TIME: test_constants.TEST_GET_ATTESTATIONS_TIME_VALUE})
        response = views.update_time_to_review_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_PATIENT_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_time_to_review_non_existent_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_NON_EXISTENT_OBJECT_ID,
            app_constants.TIME: test_constants.TEST_GET_ATTESTATIONS_TIME_VALUE})
        response = views.update_time_to_review_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_PATIENT_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_time_to_review_valid_request(self):
        test_request = request.Request
        test_request.data = json.dumps({app_constants.USER_ID: test_constants.TEST_GET_ATTESTATIONS_VALID_USER_ID,
            app_constants.TIME: test_constants.TEST_GET_ATTESTATIONS_TIME_VALUE})
        response = views.update_time_to_review_view(test_request,
            test_constants.TEST_GET_ATTESTATIONS_VALID_PATIENT_ID)
        self.assertEqual(response[1], status.HTTP_200_OK)


if __name__ == '__main__':
    unittest.main()
