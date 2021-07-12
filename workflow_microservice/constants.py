# Response Messages
INVALID_TOKEN = {"message": "Provide a valid auth token."}
TOKEN_EXPIRED = {"message": "Token has expired. Please login again to get a new token."}
REQUIRE_ADMIN = {"message": "You do not have Administrator access."}
NOT_VERIFIED = {
    "message": "Unable to verify User. Please check your credentials and then retry login."
}
LOGOUT_MSG = {"message": "Logged Out Successfully!"}
PARAM_UNAVAILABLE = {"message": "Required parameter is not available"}
INVALID_OBJECT_ID = {"message": "Invalid ObjectId provided"}

PARAM_INVALID = {"message": "Invalid parameter"}
EMAIL_SENT_RESPONSE = {"message": "Email has been sent to the user."}
INVALID_ATTRIBUTES = "Invalid attributes"
REQUEST_DATA_INVALID = "Request JSON object must be str, bytes or bytearray"

LOG_FILENAME = "worklowMicroservice"

REQUEST_BODY_EMPTY = {"message": "Request Body is empty"}
INVALID_PARAMETER_VALUES = "Invalid parameter values."

INVALID_ENCOUNTER_ID = "Requested encounterId is not valid"
INVALID_ICD_ID = "Requested icdId is not valid"
INVALID_MAPPING_ID = "Requested mappingId is not valid"


DATA_NOT_EXISTS = {
    "message": " entry does not exist against provided object id "
}

LINK_NOT_FOUND = {
    "error":" 404 URL Not Found "
}

# Database Constants
REDIS_PORT = "REDIS_PORT"
REDIS_HOST = "REDIS_HOST"
MONGO_IP = "MONGO_IP"
MONGO_USER = "MONGO_USER"
MONGO_PASSWORD = "MONGO_PASSWORD"
MONGO_PORT = "MONGO_PORT"
MICROSERVICE_DB = "MICROSERVICE_DB"
SFTP_BUCKET = 'SFTP_BUCKET'
SET = "$set"
INC = "$inc"
POSITIONAL_OPERATOR = "$"
USERS_COLLECTION = "users"
ATTESTATION_COLLECTION = "attestation"
BATCHES_COLLECTION = "batches"
BATCH_STATUS_COLLECTION = "batchStatus"
COMMENTS_COLLECTION = "comments"
COLORS_COLLECTION = "colors"
STAGES_COLLECTION = "workflows"
CONFIGURATION_COLLECTION = "configurations"
CUSTOMERS_COLLECTION = "customers"
GLOBAL_METADATA_COLLECTION = "globalmetadata"
LOCAL_METADATA_COLLECTION = "localmetadata"
PATIENT_COLLECTION = "patients"
MEDICAL_RECORDS_COLLECTION = "patients"
MEDICAL_RECORD_STATUS_COLLECTION = "patientRecordStatus"
PAGE_COLLECTION = "pages"
PATIENT_RECORD_COLLECTION = "patientRecordStatus"
ENCOUNTER_COLLECTION = "encounters"
ENCOUNTER_STATUS_COLLECTION = "encounterStatus"
LABEL_COLLECTION = "labels"
LABEL_POSITION_COLLECTION = 'label_position'
ICD_MAPPING_COLLECTION = "icdMappings"
ATTESTATION_TAG_COLLECTION = "attestationTags"
MODEL_MAPPING_COLLECTION = "commercialModelMapping"
REPORTING_VR_COLLECTION = 'reportingVr'
REPORTING_ICD_COLLECTION = 'reportingIcd'
REPORTING_REJECT_COLLECTION = 'reportingReject'
WORKFLOW_COLLECTION = 'workflows'
HOST_IP = "HOST_IP"
HOST_PORT = "HOST_PORT"
DEBUG = "DEBUG"
ENV = "ENV"
DEV_ENV = "dev"
SECRET_KEY = "SECRET_KEY"
RESET_PASSWORD_LINK = "RESET_PASSWORD_LINK"
FORGOT_PASSWORD_LINK = "FORGOT_PASSWORD_LINK"
URL = "URL"
MONGO_ID = "_id"
PATIENT_MSID = "patientMSID"
DESCENDING_ORDER = -1
ADD_TO_SET = "$addToSet"
ENCOUNTER_ID = "encounterId"
ICD_ID = "icdId"
NOT_EXIST_ENCOUNTER_ID = "Could not find any document with requested encounterId"
NOT_EXIST_ICD_ID = "Could not find any document with requested icdId"
NOT_EXIST_MAPPING_ID = "Could not find any document with requested mappingId"
DELETED = "deleted"
LABEL = "label"
REJECTED = "Rejected"

ATTESTATION = "attestation"
YEAR = "year"
PATIENT_ID = "patientID"
DOS_BOUNDARY_ID = "dosBoundaryId"
PATIENT_OBJECT_ID = "patientObjectId"
PATIENT_MSID = "patientMSID"
############
PAGE_NUMBER = 'pageNumber'
PAGE_TEXT = 'pageText'
RECORD_CONTENT_PAGE_ID_KEY = 'recordContent.pageId'
RECORD_CONTENT_PAGE_ID_FIELD = 'recordContent.$.pageId'
RECORD_CONTENT_EDIT_HISTORY_FIELD = 'recordContent.$.editHistory'
SERVICE_REVIEW_TOOL = 'Review Tool'
SERVICE_KEY = 'service'
VALUE_KEY = 'value'
TIME_STAMP = 'timeStamp'
ICDS = "icds"

AGGREGATE_UNWIND = '$unwind'
AGGREGATE_RECORD_CONTENT = '$recordContent'
AGGREGATE_MATCH = '$match'
RECORD_CONTENT_PAGE = 'recordContent.page'
AGGREGATE_PROJECT = '$project'
PAGE_ID = 'pageId'
AGGREGATE_RECORD_PAGE_ID = '$recordContent.pageId'
INDEX = 0
CONTENT = 'content'

PATIENT_ID_INVALID = "Given patientId is invalid"
PATIENT_ID_NON_EXISTENT = "Given patientId does not exist"
PAGE_NUMBER_NON_EXISTENT = "Given pageNumber does non exist"
ICD_MISSING_PAYLOAD = "ICD is missing from the payload"
############

KEY_INVALID = "KEY_INVALID"
KEY_NOT_FOUND = "KEY_NOT_FOUND"
UPDATE_ERROR = "UPDATE_ERROR"
# METHODS
GET = "GET"
POST = "POST"
PUT = "PUT"
PATCH = "PATCH"
DELETE = "DELETE"

# FLAGS
ZERO = 0
ONE = 1
TWO = 2
THREE = 3
FOUR = 4

# TestCases Constants
TEST_LOGIN_USER = "testuser"
TEST_LOGIN_USER_PASSWORD = "testuser1234"

ERROR = "error"
NOT_FOUND = " not found"

MESSAGE = "message"
STATUS = "status"
VALID = "valid"

INTERNAL_ERROR = "internal error"

# Log level
LOG_LEVEL = "LOG_LEVEL"

ELEM_MATCH = "$elemMatch"

MONGO_UPDATED = "updatedExisting"

MONGO_LEFTOUT = "leftNotProcessed"

S3 = 's3'

SUBMITTED_BATCH_RETENTION_DAYS = 30

# Key ID Fields
MEDICAL_RECORD_ID = 'medical_record_id'
PREVIOUS_MEDICAL_RECORD_ID = 'previous_medical_record_id'
