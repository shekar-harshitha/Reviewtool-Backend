from datetime import datetime
import constants as microservice_constants

# UPDTAE ICD CODE STATUS
TEST_GET_ATTESTATIONS_INVALID_OBJECT_ID = ''
TEST_GET_ATTESTATIONS_INVALID_ENCOUNTER_ID = ''
TEST_GET_ATTESTATIONS_NON_EXISTENT_ENCOUNTER_ID = ''
TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID = ''
TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID_ATTESTATION = ''
TEST_GET_ATTESTATIONS_VALID_ENCOUNTER_ID_NO_ATTESTATION = ''

TEST_GET_ATTESTATIONS_VALID_ICD_ID = ''

TEST_GET_ATTESTATIONS_VALID_STATE_ID = ''

TEST_INVALID_REQUEST_EMPTY = {}
TEST_VALID_REQUEST = {
    "status": ""
}


# Delete encounter
YEAR = datetime.now().year
ADD_PATIENT_TEST_PAYLOAD = {
    microservice_constants.YEAR: YEAR,
    microservice_constants.PATIENT_ID: "Test" + str(YEAR)
}

ADD_ICD_TEST_PAYLOAD = {
    'icd': 'E09.44',
    'hcc': 'HCC09.44',
    'rxhcc': 'RXHCC09.44',
    'confidence': 90,
}

UPDATE_ICD_TEST_PAYLOAD = {
    'icd': 'E19.14',
    'hcc': 'HCC19.14',
    'rxhcc': 'RXHCC19.14',
    'confidence': 80,
}

INVALID_ICD_TEST_PAYLOAD = {
    'hcc': 'HCC19.14',
    'rxhcc': 'RXHCC19.14',
    'confidence': 80,
}

