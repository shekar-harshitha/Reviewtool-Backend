import json
from flask_api import status, request
import unittest
from bson import ObjectId

import app.encounter.constants as app_constants
import app.encounter.tests.test_encounter_data as test_encounter_helpers
import app.encounter.tests.test_encounter_constants as test_constants
from app.encounter import views

# For maintainability, scalability, readability, every API has its own test class


class TestAddEncounter(unittest.TestCase):

    patient_object_id_zero_encounter = None
    page_object_id = None

    @classmethod
    def setUpClass(cls):

        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

        patient_id_zero_encounter = test_encounter_helpers.add_patient_zero_encounters()
        cls.patient_object_id_zero_encounter = patient_id_zero_encounter

        cls.page_object_id = test_encounter_helpers.add_page(cls.patient_object_id_zero_encounter)
        cls.valid_initialize_request_encounter = {
            app_constants.DOS_BOUNDARY_ID: "26",
            app_constants.START_PAGE_ID: cls.page_object_id
        }

    def test_empty_request_initialize_encounter(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_REQUEST_EMPTY
        )
        response = views.initialize_encounter(
            test_request,
            self.patient_object_id_zero_encounter
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_request_initialize_encounter(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_REQUEST_INITIALIZE_ENCOUNTER
        )
        response = views.initialize_encounter(
            test_request,
            self.patient_object_id_zero_encounter
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_patient_object_id_initialize_encounter(self):
        test_request = request.Request
        test_request.data = json.dumps(
            self.valid_initialize_request_encounter
        )
        response = views.initialize_encounter(
            test_request,
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_patient_entry_id_initialize_encounter(self):
        test_request = request.Request
        test_request.data = json.dumps(
            self.valid_initialize_request_encounter
        )
        response = views.initialize_encounter(
            test_request,
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_exist_encounter_entry_initialize_encounter(self):
        test_request = request.Request
        test_request.data = json.dumps(
            self.valid_initialize_request_encounter
        )
        response = views.initialize_encounter(
            test_request,
            self.patient_object_id_zero_encounter
        )
        self.assertEqual(response[1], status.HTTP_200_OK)

    def test_invalid_page_object_id_initialize_encounter(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INITIALIZE_INVALID_PAGE_OBJECT_ID
        )
        response = views.initialize_encounter(
            test_request,
            self.patient_object_id_zero_encounter
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_page_entry_id_initialize_encounter(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INITIALIZE_INVALID_PAGE_ENTRY_ID
        )
        response = views.initialize_encounter(
            test_request,
            self.patient_object_id_zero_encounter
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_valid_initialize_request_initialize_encounter(self):
        test_request = request.Request
        test_request.data = json.dumps(
            self.valid_initialize_request_encounter
        )
        response = views.initialize_encounter(
            test_request,
            self.patient_object_id_zero_encounter
        )
        self.assertEqual(response[1], status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        test_encounter_helpers.remove_patient_encounters(cls.patient_object_id_zero_encounter)
        test_encounter_helpers.remove_page(cls.page_object_id)


class TestUpdateEncounterEndPagePosition(unittest.TestCase):

    patient_object_id = None
    page_object_id = None

    @classmethod
    def setUpClass(cls):

        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

        patient_id, encounter_id = test_encounter_helpers.add_encounter_position()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id

        cls.page_object_id = test_encounter_helpers.add_page(cls.patient_object_id)
        cls.valid_initialize_request_encounter = {
            app_constants.END_PAGE_ID: cls.page_object_id
        }

    def test_empty_request_update_end_page(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_REQUEST_EMPTY
        )
        response = views.update_encounter_end_position(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_request_update_end_page(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_END_PAGE_REQUEST
        )
        response = views.update_encounter_end_position(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_encounter_object_id_update_end_page(self):
        test_request = request.Request
        test_request.data = json.dumps(
            self.valid_initialize_request_encounter
        )
        response = views.update_encounter_end_position(
            test_request,
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_encounter_entry_id_update_end_page(self):
        test_request = request.Request
        test_request.data = json.dumps(
            self.valid_initialize_request_encounter
        )
        response = views.update_encounter_end_position(
            test_request,
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_invalid_page_object_id_update_end_page(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_END_PAGE_OBJECT_ID
        )
        response = views.update_encounter_end_position(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_page_entry_id_update_end_page(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_END_PAGE_ENTRY_ID
        )
        response = views.update_encounter_end_position(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_valid_update_end_page_update_end_page(self):
        test_request = request.Request
        test_request.data = json.dumps(
            self.valid_initialize_request_encounter
        )
        response = views.update_encounter_end_position(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response[1], status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        test_encounter_helpers.remove_patient_encounters(cls.patient_object_id)
        test_encounter_helpers.remove_page(cls.page_object_id)


class TestAddDOSEncounter(unittest.TestCase):

    patient_object_id = None

    @classmethod
    def setUpClass(cls):
        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())
        patient_id, encounter_id = test_encounter_helpers.add_encounter()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id

    def test_empty_request_add_dos(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_REQUEST_EMPTY
        )
        response = views.add_dos_encounters(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_request_add_dos(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_END_PAGE_REQUEST
        )
        response = views.add_dos_encounters(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_encounter_object_id_add_dos(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_VALID_ADD_DOS_REQUEST
        )
        response = views.add_dos_encounters(
            test_request,
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_encounter_entry_id_add_dos(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_VALID_ADD_DOS_REQUEST
        )
        response = views.add_dos_encounters(
            test_request,
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_valid_add_dos(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_VALID_ADD_DOS_REQUEST
        )
        response = views.add_dos_encounters(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response[1], status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        test_encounter_helpers.remove_encounter(cls.patient_object_id)


class TestUpdateAttestationEncounter(unittest.TestCase):

    user_object_id = None
    status_object_id = None
    patient_object_id = None

    @classmethod
    def setUpClass(cls):

        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

        user_id = test_encounter_helpers.add_user()
        status_id = test_encounter_helpers.add_status()
        cls.user_object_id = user_id
        cls.status_object_id = status_id

        patient_id, encounter_id = test_encounter_helpers.add_encounter()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id

    def test_update_attestation_invalid_encounter_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_attestation_view(
            test_request,
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_encounter_id(self):
        test_request = request.Request
        test_request.data = json.dumps(test_constants.TEST_INVALID_REQUEST_EMPTY)
        response = views.update_attestation_view(
            test_request,
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_invalid_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.ENCOUNTER_ATTESTATION: {app_constants.DOS: False},
                app_constants.USER_ID: self.invalid_object_id,
                app_constants.STATUS: self.status_object_id
            }
        )
        response = views.update_attestation_view(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_user_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.ENCOUNTER_ATTESTATION: {app_constants.DOS: False},
                app_constants.USER_ID: self.non_existent_object_id,
            }
        )
        response = views.update_attestation_view(
            test_request, self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_invalid_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.ENCOUNTER_ATTESTATION: {app_constants.DOS: False},
                app_constants.USER_ID: self.user_object_id,
                app_constants.STATUS: self.invalid_object_id,
            }
        )
        response = views.update_attestation_view(
            test_request, self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_attestation_non_existent_state_id(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.ENCOUNTER_ATTESTATION: {app_constants.DOS: False},
                app_constants.USER_ID: self.user_object_id,
                app_constants.STATUS: self.non_existent_object_id,
            }
        )
        response = views.update_attestation_view(
            test_request, self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_attestation_valid_request(self):
        test_request = request.Request
        test_request.data = json.dumps(
            {
                app_constants.ENCOUNTER_ATTESTATION: {app_constants.DOS: False},
                app_constants.USER_ID: self.user_object_id,
                app_constants.STATUS: self.status_object_id,
            }
        )
        response = views.update_attestation_view(
            test_request, self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        test_encounter_helpers.remove_encounter(cls.patient_object_id)
        test_encounter_helpers.remove_user(cls.user_object_id)
        test_encounter_helpers.remove_status(cls.status_object_id)


class TestGetEncounter(unittest.TestCase):

    patient_object_id = None
    patient_object_id_zero_encounter = None

    @classmethod
    def setUpClass(cls):

        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

        patient_id = test_encounter_helpers.add_patient_encounters()
        cls.patient_object_id = patient_id
        patient_id_zero_encounter = test_encounter_helpers.add_patient_zero_encounters()
        cls.patient_object_id_zero_encounter = patient_id_zero_encounter

    def test_invalid_patient_id(self):
        response = views.get_patient_encounters(
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_existent_patient_id(self):
        response = views.get_patient_encounters(
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_valid_patient_id(self):
        response = views.get_patient_encounters(
            self.patient_object_id
        )
        self.assertEqual(response[1], status.HTTP_200_OK)

    def test_multiple_encounters(self):
        response = views.get_patient_encounters(
            self.patient_object_id
        )
        self.assertGreater(len(response[0].get_json()), 1)

    def test_zero_encounters(self):
        response = views.get_patient_encounters(
            self.patient_object_id_zero_encounter
        )
        self.assertEqual(len(response[0].get_json()), 0)

    @classmethod
    def tearDownClass(cls):
        test_encounter_helpers.remove_patient_encounters(cls.patient_object_id)
        test_encounter_helpers.remove_patient_encounters(cls.patient_object_id_zero_encounter)


class TestGetEncounterAttestation(unittest.TestCase):

    patient_object_id = None

    @classmethod
    def setUpClass(cls):

        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

        patient_id, encounter_id = test_encounter_helpers.add_patient_encounter_attestation()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id

    def test_invalid_patient_id(self):
        response = views.get_encounter_attestations(
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_existent_patient_id(self):
        response = views.get_encounter_attestations(
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_valid_patient_id(self):
        response = views.get_encounter_attestations(
            self.encounter_object_id
        )
        self.assertEqual(response[1], status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        test_encounter_helpers.remove_patient_encounters(cls.patient_object_id)


class TestGetLastDOSBoundaryNumber(unittest.TestCase):

    patient_object_id = None

    @classmethod
    def setUpClass(cls):

        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

        patient_id = test_encounter_helpers.add_patient_encounters()
        cls.patient_object_id = patient_id

    def test_invalid_patient_id(self):
        response = views.get_last_dos_boundary(
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_existent_patient_id(self):
        response = views.get_last_dos_boundary(
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_valid_patient_id(self):
        response = views.get_last_dos_boundary(
            self.patient_object_id
        )
        response_data = json.loads(response.get_data())
        self.assertEqual(response_data[app_constants.BOUNDARY_NUMBER], 2)

    @classmethod
    def tearDownClass(cls):
        test_encounter_helpers.remove_patient_encounters(cls.patient_object_id)


class TestDeleteEncounter(unittest.TestCase):
    patient_object_id = None

    @classmethod
    def setUpClass(cls):
        patient_id, encounter_id = test_encounter_helpers.add_encounter()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id
        cls.dos_id = 1
        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

    def test_delete_encounter_non_existent_encounter_id(self):
        response = views.deletion_encounter(self.non_existent_object_id, self.dos_id)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_encounter_invalid_encounter_id(self):
        response = views.deletion_encounter(self.invalid_object_id, self.dos_id)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_encounter_valid_encounter_id(self):
        response = views.deletion_encounter(self.patient_object_id, self.dos_id)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        test_encounter_helpers.remove_encounter(cls.patient_object_id)


class TestAddEncounterFinalReviewTool(unittest.TestCase):

    patient_object_id = None

    @classmethod
    def setUpClass(cls):

        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

        patient_id = test_encounter_helpers.add_patient_zero_encounters()
        cls.patient_object_id = patient_id

    def test_empty_request_initialize_encounter_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_REQUEST_EMPTY
        )
        response = views.initialize_encounter_finalreviewtool(
            test_request,
            self.patient_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_request_initialize_encounter_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_ADD_EDIT_ENCOUNTER_FRT
        )
        response = views.initialize_encounter_finalreviewtool(
            test_request,
            self.patient_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_patient_object_id_initialize_encounter_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_ADD_EDIT_ENCOUNTER_FRT
        )
        response = views.initialize_encounter_finalreviewtool(
            test_request,
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_patient_entry_id_initialize_encounter_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_ADD_EDIT_ENCOUNTER_FRT
        )
        response = views.initialize_encounter_finalreviewtool(
            test_request,
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_valid_initialize_request_initialize_encounter_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_ADD_EDIT_ENCOUNTER_FRT
        )
        response = views.initialize_encounter_finalreviewtool(
            test_request,
            self.patient_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        test_encounter_helpers.remove_patient_encounters(cls.patient_object_id)


class TestEditEncounterFinalReviewTool(unittest.TestCase):

    patient_object_id = None

    @classmethod
    def setUpClass(cls):

        cls.invalid_object_id = str(ObjectId())[:-2]
        cls.non_existent_object_id = str(ObjectId())

        patient_id, encounter_id = test_encounter_helpers.add_patient_encounter_finalreviewtool()
        cls.patient_object_id = patient_id
        cls.encounter_object_id = encounter_id

    def test_empty_request_update_encounter_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_REQUEST_EMPTY
        )
        response = views.update_encounter_finalreviewtool(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_request_update_encounter_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_INVALID_ADD_EDIT_ENCOUNTER_FRT
        )
        response = views.update_encounter_finalreviewtool(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_patient_object_id_update_encounter_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_ADD_EDIT_ENCOUNTER_FRT
        )
        response = views.update_encounter_finalreviewtool(
            test_request,
            self.invalid_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_patient_entry_id_update_encounter_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_ADD_EDIT_ENCOUNTER_FRT
        )
        response = views.update_encounter_finalreviewtool(
            test_request,
            self.non_existent_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_valid_initialize_request_update_encounter_finalreviewtool(self):
        test_request = request.Request
        test_request.data = json.dumps(
            test_constants.TEST_ADD_EDIT_ENCOUNTER_FRT
        )
        response = views.update_encounter_finalreviewtool(
            test_request,
            self.encounter_object_id
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        test_encounter_helpers.remove_patient_encounters(cls.patient_object_id)


if __name__ == '__main__':
    unittest.main()
