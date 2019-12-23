# Response Messages
INVALID_TOKEN = {"message": "Provide a valid auth token."}
TOKEN_EXPIRED = {"message": "Token has expired. Please login again to get a new token."}
NOT_VERIFIED = {
    "message": "Unable to verify User. Please check your credentials and then retry login."
}
LOGOUT_MSG = {"message": "Logged Out Successfully!"}
PARAM_UNAVAILABLE = {"message": "Required parameter is not available"}
INVALID_OBJECT_ID = {"message": "Invalid ObjectId provided"}

PARAM_INVALID = {"message": "Invalid parameter"}
EMAIL_SENT_RESPONSE = {"message": "Email has been sent to the user."}
LOG_FILENAME = "worklowMicroservice"

REQUEST_BODY_EMPTY = {"message": "Request Body is empty"}
INVALID_PARAMETER_VALUES = "Invalid parameter values."

# Database Constants
MONGO_IP = "MONGO_IP"
MONGO_PORT = "MONGO_PORT"
MICROSERVICE_DB = "MICROSERVICE_DB"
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
PATIENT_RECORD_COLLECTION = "patientRecordStatus"
ENCOUNTER_COLLECTION = "encounters"
HOST_IP = "HOST_IP"
HOST_PORT = "HOST_PORT"
DEBUG = "DEBUG"
ENV = "ENV"
DEV_ENV = "dev"
SECRET_KEY = "SECRET_KEY"
API_GATEWAY_STAGE = "API_GATEWAY_STAGE"
RESET_PASSWORD_LINK = "RESET_PASSWORD_LINK"
FORGOT_PASSWORD_LINK = "FORGOT_PASSWORD_LINK"
URL = "URL"
MONGO_ID = "_id"
PATIENT_MSID = "patientMSID"
DESCENDING_ORDER = -1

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


MESSAGE = "message"
STATUS = "status"


INTERNAL_ERROR = "internal error"

# Log level
LOG_LEVEL = "LOG_LEVEL"
