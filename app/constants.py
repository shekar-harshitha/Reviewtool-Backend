# Response Messages
INVALID_TOKEN = {"message": "Provide a valid auth token."}
TOKEN_EXPIRED = {"message": "Token has expired. Please login again to get a new token."}
NOT_VERIFIED = {
    "message": "Unable to verify User. Please check your credentials and then retry login."
}
LOGOUT_MSG = {"message": "Logged Out Successfully!"}
PARAM_UNAVAILABLE = {"message": "Required parameter is not available"}

PARAM_INVALID = {"message": "Invalid parameter"}
EMAIL_SENT_RESPONSE = {"message": "Email has been sent to the user."}
LOG_FILENAME = "worklowMicroservice"

REQUEST_BODY_EMPTY = {"message": "Request Body is empty"}

# Database Constants
MONGO_IP = "MONGO_IP"
MONGO_PORT = "MONGO_PORT"
MICROSERVICE_DB = "MICROSERVICE_DB"
REVIEWTOOL_DB = "REVIEWTOOL_DB"
SET = "$set"
INC = "$inc"
USERS_COLLECTION = "users"
COLORS_COLLECTION = "colors"
STAGES_COLLECTION = "workflows"
CONFIGURATION_COLLECTION = "configurations"
CUSTOMERS_COLLECTION = "customers"
GLOBAL_METADATA_COLLECTION = "globalmetadata"
LOCAL_METADATA_COLLECTION = "localmetadata"
PATIENT_COLLECTION = "patients"
PAGE_COLLECTION = "pages"
PATIENT_RECORD_COLLECTION = 'patientRecordStatus'
HOST_IP = "HOST_IP"
HOST_PORT = "HOST_PORT"
DEBUG = "DEBUG"
ENV = "ENV"
SECRET_KEY = "SECRET_KEY"
<<<<<<< HEAD
API_GATEWAY_STAGE = 'API_GATEWAY_STAGE'
=======
API_GATEWAY_STAGE = "API_GATEWAY_STAGE"

>>>>>>> 6d3066699b610f86c8281df1697c45fab4120447
# METHODS
GET = "GET"
POST = "POST"
PUT = "PUT"
PATCH = "PATCH"

# TestCases Constants
TEST_LOGIN_USER = "testuser"
TEST_LOGIN_USER_PASSWORD = "testuser1234"

ERROR = "error"
NOT_FOUND = " not found"

MONGO_ID = '_id'
PATIENT_MSID = 'patientMSID'
