import unittest
import json
from flask_api import status, request
from bson import ObjectId
from workflow_mangement_view.views import get_all_medical_charts
import workflow_mangement_view.views as views
import workflow_mangement_view.constants as app_constants
import workflow_mangement_view.tests.test_workflow_management_view_constants as test_constants
import app.workflow_mangement_view.tests.test_workflow_management_view_data as test_wmv_helpers

# For maintainability, scalability, readability, every API has its own test class


class TestTimeToReview(unittest.TestCase):

    user_object_id = None
    patient_object_id = None

    @classmethod
    def setUpClass(cls):

        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

        user_id = test_wmv_helpers.add_user()
        cls.user_object_id = user_id

        patient_id = test_wmv_helpers.add_patient()
        cls.patient_object_id = patient_id

    def test_update_time_to_review_invalid_patient_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_REQUEST_EMPTY
        )
        response = views.update_time_to_review_view(
            test_request,
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_time_to_review_non_existent_patient_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_REQUEST_EMPTY
        )
        response = views.update_time_to_review_view(
            test_request,
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_time_to_review_invalid_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps({
            app_constants.USER_ID:
                self.invalid_object_id,
            app_constants.TIME: test_constants.TEST_GET_ATTESTATIONS_TIME_VALUE
        })
        response = views.update_time_to_review_view(
            test_request,
            self.patient_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_time_to_review_non_existent_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps({
            app_constants.USER_ID:
                self.non_existent_object_id,
            app_constants.TIME:
                test_constants.TEST_GET_ATTESTATIONS_TIME_VALUE
        })
        response = views.update_time_to_review_view(
            test_request,
            self.patient_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_time_to_review_valid_request(self):
        test_request = request.Request
        test_request.data = json.dumps({
            app_constants.USER_ID: self.user_object_id,
            app_constants.TIME: test_constants.TEST_GET_ATTESTATIONS_TIME_VALUE
        })
        response = views.update_time_to_review_view(
            test_request,
            self.patient_object_id
        )

        self.assertEqual(response[1], status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        test_wmv_helpers.remove_patient(cls.patient_object_id)
        test_wmv_helpers.remove_user(cls.user_object_id)


class TestGetAllCharts(unittest.TestCase):
    def test_get_all_medical_charts(self):
        response = get_all_medical_charts(None)
        self.assertEqual(response[1], status.HTTP_200_OK)


class TestUpdateAttestation(unittest.TestCase):

    user_object_id = None
    patient_object_id = None
    state_object_id = None

    @classmethod
    def setUpClass(cls):

        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

        user_id = test_wmv_helpers.add_user()
        cls.user_object_id = user_id

        patient_id = test_wmv_helpers.add_patient()
        cls.patient_object_id = patient_id

        state_id = test_wmv_helpers.add_state()
        cls.state_object_id = state_id

    def test_update_attestation_invalid_patient_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_REQUEST_EMPTY
        )
        response = views.update_attestation_view(
            test_request,
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_encounter_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_REQUEST_EMPTY
        )
        response = views.update_attestation_view(
            test_request,
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_invalid_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps({
            app_constants.ATTESTOR:
                self.invalid_object_id,
            app_constants.ATTESTATION_STATE:
                self.state_object_id
        })
        response = views.update_attestation_view(
            test_request,
            self.patient_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps({
            app_constants.ATTESTOR:
                self.non_existent_object_id,
            app_constants.ATTESTATION_STATE:
                self.state_object_id
        })
        response = views.update_attestation_view(
            test_request,
            self.patient_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_invalid_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps({
            app_constants.ATTESTOR:
                self.user_object_id,
            app_constants.ATTESTATION_STATE:
                self.invalid_object_id
        })
        response = views.update_attestation_view(
            test_request,
            self.patient_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps({
            app_constants.ATTESTOR:
                self.user_object_id,
            app_constants.ATTESTATION_STATE:
                self.non_existent_object_id
        })
        response = views.update_attestation_view(
            test_request,
            self.patient_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_valid_request(self):
        test_request = request.Request
        test_request.data = json.dumps({
            app_constants.ATTESTOR:
                self.user_object_id,
            app_constants.ATTESTATION_STATE:
                self.state_object_id
        })
        response = views.update_attestation_view(
            test_request,
            self.patient_object_id
        )
        self.assertEqual(response[1], status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        test_wmv_helpers.remove_patient(cls.patient_object_id)
        test_wmv_helpers.remove_user(cls.user_object_id)
        test_wmv_helpers.remove_state(cls.state_object_id)


if __name__ == '__main__':
    unittest.main()
