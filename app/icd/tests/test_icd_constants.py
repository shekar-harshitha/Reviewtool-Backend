from datetime import datetime
import constants as microservice_constants

YEAR = datetime.now().year

# UPDTAE ICD CODE STATUS
TEST_INVALID_REQUEST_EMPTY = {}
ADD_STATUS_TEST_PAYLOAD = {
    microservice_constants.LABEL: "Test" + str(YEAR)
}

# Delete encounter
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

