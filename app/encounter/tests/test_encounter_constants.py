from datetime import datetime
import constants as microservice_constants
import app.encounter.constants as app_constants
from bson import ObjectId

TEST_INVALID_REQUEST_EMPTY = {}

# Add Encounter
TEST_INVALID_REQUEST_INITIALIZE_ENCOUNTER = {
    "id": "24"
}

TEST_INITIALIZE_INVALID_PAGE_OBJECT_ID = {
    app_constants.DOS_BOUNDARY_ID: "500",
    app_constants.START_PAGE_ID: str(ObjectId())[:-2]
}

TEST_INITIALIZE_INVALID_PAGE_ENTRY_ID = {
    app_constants.DOS_BOUNDARY_ID: "500",
    app_constants.START_PAGE_ID: str(ObjectId())
}

# Delete encounter
TIMENOW = datetime.now()
YEAR = str(TIMENOW.year)
ADD_PATIENT_TEST_PAYLOAD = {
    microservice_constants.YEAR: YEAR,
    microservice_constants.PATIENT_ID: "Testa" + YEAR
}

ADD_PATIENT_ZERO_ENCOUNTER_TEST_PAYLOAD = {
    microservice_constants.YEAR: YEAR,
    microservice_constants.PATIENT_ID: "Testb" + YEAR
}

ADD_STATUS_TEST_PAYLOAD = {
    microservice_constants.LABEL: "Test" + YEAR
}

ADD_USER_TEST_PAYLOAD = {
    "username": "test",
    "password": "$2b$12$wfF9PaGfnYWfQV12sZTYleWfL0HDsvK/MDUjXs7/c35dVxifUwYpO",
    "name": "user",
    "email": "test.user@testing.net"
}

ADD_ICD_TEST_PAYLOAD = {
    'icd': 'E09.44',
    'hcc': 'HCC09.44',
    'rxhcc': 'RXHCC09.44',
    'confidence': 90,
}

ADD_ATTESTATION = {
    "DOS": True,
    "patientName": True,
    "patientDob": True,
    "clinicianName": True,
    "clinicianSignature": True,
    "clinicianCertification": True,
    "proofOfFacetoFace": False,
    "hccPresent": True,
    "attestButton": "Non-Compliant",
    "userId": 1
}


# update end position
TEST_INVALID_END_PAGE_REQUEST = {
    'wrongParam': 'nothing'
}

TEST_INVALID_END_PAGE_OBJECT_ID = {
    app_constants.END_PAGE_ID: str(ObjectId())[:-2]
}

TEST_INVALID_END_PAGE_ENTRY_ID = {
    app_constants.END_PAGE_ID: str(ObjectId())
}

# add dos
TEST_VALID_ADD_DOS_REQUEST = {
    app_constants.DOS: str(TIMENOW.month) + "/" + str(TIMENOW.day) + "/" + str(TIMENOW.year)
}

# Add/Edit an Encounter/DOS from Final Review Tool
TEST_ADD_EDIT_ENCOUNTER_FRT = {
    app_constants.DOS: "12/11/2020",
    app_constants.DOB: "19901020",
    app_constants.PROVIDER: "John Smith",
    app_constants.PATIENT_NAME: "Sample Provider"
}

# Add/Edit an Encounter/DOS from Final Review Tool
TEST_INVALID_ADD_EDIT_ENCOUNTER_FRT = {
    app_constants.DOS: "12/11/2019",
    app_constants.PROVIDER: "John Smith",
    app_constants.PATIENT_NAME: "Sample Provider"
}