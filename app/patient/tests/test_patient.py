# flake8: noqa
import unittest
import json
from flask_api import status
from patient.views import ocr_status
import patient.constants as app_constants
import patient.tests.test_patient_constants as test_constants 


class PatientTestCase(unittest.TestCase):


    def test_ocr_status_not_existent_year_patient_id(self):
        response = ocr_status(test_constants.TEST_CHECK_OCR_STATUS_INVALID_PATIENT_ID,
        test_constants.TEST_CHECK_OCR_STATUS_INVALID_YEAR)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


    def test__ocr_status_existent_year_patient_id(self):
        response = ocr_status(test_constants.TEST_CHECK_OCR_STATUS_VALID_PATIENT_ID,
        test_constants.TEST_CHECK_OCR_STATUS_VALID_YEAR)
        self.assertEqual(response[1], status.HTTP_200_OK)


if __name__ == '__main__':
    unittest.main()
