import unittest
from flask_api import status
from encounter.views import get_encounter_attestations
import encounter.constants as app_constants


class EncounterTestCase(unittest.TestCase):
    def test_attestation_invalid_encounter_id(self):
        response = get_encounter_attestations(app_constants.TEST_INVALID_ENCOUNTER_ID)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_attestation_non_existent_encounter_id(self):
        response = get_encounter_attestations(app_constants.TEST_NON_EXISTENT_ENCOUNTER_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_attestation_valid_encounter_id(self):
        response = get_encounter_attestations(app_constants.TEST_VALID_ENCOUNTER_ID)
        self.assertEqual(response[0].status_code, status.HTTP_200_OK)

    def test_attestation_get_attestation(self):
        response = get_encounter_attestations(app_constants.TEST_VALID_ENCOUNTER_ID)
        self.assertIn(app_constants.ENCOUNTER_ATTESTATION, response[0].get_json())

    def test_attestation_has_attestations(self):
        response = get_encounter_attestations(app_constants.TEST_VALID_ENCOUNTER_ID_ATTESTATION)
        keys = response[0].get_json()[app_constants.ENCOUNTER_ATTESTATION].keys()
        self.assertGreater(len(keys), 0)

    def test_attestation_zero_attestations(self):
        response = get_encounter_attestations(app_constants.TEST_VALID_ENCOUNTER_ID_NO_ATTESTATION)
        keys = response[0].get_json()[app_constants.ENCOUNTER_ATTESTATION].keys()
        self.assertEqual(len(keys), 0)


if __name__ == '__main__':
    unittest.main()
