from datetime import datetime
import constants as microservice_constants

TEST_INVALID_REQUEST_EMPTY = {}

TEST_GET_ATTESTATIONS_TIME_VALUE = 44

TIMENOW = datetime.now()
YEAR = str(TIMENOW.year)
ADD_PATIENT_TEST_PAYLOAD = {
    microservice_constants.YEAR: YEAR,
    microservice_constants.PATIENT_ID: "Testa" + YEAR
}

ADD_USER_TEST_PAYLOAD = {
    "username": "test",
    "password": "$2b$12$wfF9PaGfnYWfQV12sZTYleWfL0HDsvK/MDUjXs7/c35dVxifUwYpO",
    "name": "user",
    "email": "test.user@testing.net"
}

ADD_STATUS_TEST_PAYLOAD = {
    microservice_constants.LABEL: "Test" + YEAR
}
