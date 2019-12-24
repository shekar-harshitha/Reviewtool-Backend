# flake8: noqa
import unittest
from flask_api import status
from bson import ObjectId
from encounter.views import get_patient_encounters
from encounter.models import get_provider_information
import encounter.constants as app_constants
import encounter.tests.test_encounter_constants as test_constants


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


if __name__ == '__main__':
    unittest.main()
