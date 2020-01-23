import unittest
from bson import ObjectId
from flask_api import status
from patient.views import ocr_status
from patient.tests.test_patient_data import add_patient, remove_patient
import patient.constants as app_constants
from patient.tests.test_patient_constants import ADD_PATIENT_TEST_PAYLOAD


class PatientTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        patient_id = add_patient()
        cls.patient_object_id = patient_id
        cls.patient_file_name = ADD_PATIENT_TEST_PAYLOAD[app_constants.PATIENT_ID]
        cls.patient_year = ADD_PATIENT_TEST_PAYLOAD[app_constants.YEAR]
        cls.patient_invalid_file_name = str(ObjectId())
        cls.patient_invalid_year = ADD_PATIENT_TEST_PAYLOAD[app_constants.YEAR] + 5

    def test_ocr_status_not_existent_year_patient_id(self):
        response = ocr_status(self.patient_invalid_file_name, self.patient_invalid_year)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test__ocr_status_existent_year_patient_id(self):
        response = ocr_status(self.patient_file_name, self.patient_year)
        self.assertEqual(response[1], status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        remove_patient(cls.patient_object_id)


if __name__ == '__main__':
    unittest.main()
