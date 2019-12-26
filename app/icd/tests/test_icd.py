import unittest
import json
from flask_api import status, request
import icd.views as views
import icd.constants as app_constants
import icd.tests.test_icd_constants as test_constants 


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
