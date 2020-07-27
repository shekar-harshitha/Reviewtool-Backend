# WorkFlowManagementView Constants
REQUEST_BODY_EMPTY = {"error": "Request Body is empty"}
USER_ID_NOT_FOUND = {"error": "Request body does not contain user ID."}
STATE_FOUND = {"error": "Request body does not contain state."}
ASSIGNED_DATE_NOT_FOUND = {"error": "Request body does not contain Assigned Date."}
PATIENT_ID_NOT_FOUND = {"error": "Request body does not contain patient ID."}
# YEAR_NOT_FOUND = {"error": "Request body does not contain Year."}
INVALID_PARAMETERS = {"error": "Parameter values are invalid"}
INVALID_PARAMETER_VALUES = "Invalid parameter values."
ERROR = "error"
NOT_FOUND = " not found"

USER_ID = "userId"
BATCH_ID = 'batch_id'
BATCHID = "batchID" #represents batchName
BATCHNAME = "batchName"
STATE = "state"
ASSIGNEE = "assignee"
ASSIGNED_DATE = "assigned_date"
PATIENT_ID = "patientId"
PATIENTID = "patientID"
PATIENT_MSID = "patientMSID"
PATIENT_OBJECT_ID = "patientObjectId"
STATEHISTORY_STATE = "stateHistory.state"
STATEHISTORY_TIMESTAMP = "stateHistory.timestamp"
STATEHISTORY_SET_ASSIGNEE = "stateHistory.$.assignee"
STATEHISTORY_SET_ASSIGNED_DATE = "stateHistory.$.assignedDate"
ASSIGNED_DATE_MONGO_KEY = "assignedDate"
STATEHISTORY_SET_TIMESTAMP = "stateHistory.$.timestamp"
# YEAR = "patients"
TIME_STAMP = "time_stamp"
TIME_STAMP_MONGO_KEY = "timestamp"
MESSAGE = "message"
STATEHISTORY = "stateHistory"
COMMENT = "comment"
COMMENTS = "comments"
VALID = "valid"
RECORD_STATUS = "RecordStatus"
PRIORITY = "priority"
TYPE = "type"

ATTESTOR = "attestor"
ATTESTATION_STATE = "attestationState"
ATTESTATION = "attestation"

TIME = "time"
REVIEWER = "reviewer"
TIME_TO_REVIEW = "timeToReview"

MONGO_ID = "_id"

PATIENT_OR_STATE_INVALID = {"error": "Invalid Patient ID or State."}
PATIENT_INVALID = {"error": "Invalid Patient ID."}
NO_DOC_UPDATED = {"message": "Same value passed, Updated with same value as it was."}

ATTESTATION_UPDATED_SUCCESSFULLY = "attestation updated successfully"
TIME_TO_REVIEW_ADDED_SUCCESSFULLY = "time to review added successfully"


TOKEN = "token"
TOKEN_EXPIRE_DELTA = "TOKEN_EXPIRE_DELTA"
TOKEN_EXPIRY_MINUTES = "token_expiration"


ERROR = 'Error'
ERROR_MESSAGE_SERVICE = "Could not update the assignee. SERVICE ERROR: "
ERROR_MESSAGE_KEY = "Could not find the requested configuration value. KEY ERROR: "
ASSIGNEED = 'assigned'

LOOKUP = '$lookup'
LOCALFIELD = 'localField'
FORIEGN_FIELD = 'foreignField'
OCR_CHARTS = 'ocr_charts'
UNWIND = '$unwind'
PUSH_PATIENT_ID = {'$push': '$patientID'}
OCR_CHARTS_STATEHISTORY = '$ocr_charts.stateHistory'
SORT = '$sort'
OCR_CHARTS_STATEHISTORY_TIME = 'ocr_charts.stateHistory.timestamp'
GROUP = '$group'
MATCH = '$match'

PDF_PAGES = 'numberOfPages'
PUSH_PDF = {'$push': '$pdfPages'}
HISTORY  = 'history'
PUSH = '$push'
PROJECT = '$project'
ARRAY_ELEMENT_AT = '$arrayElemAt'



TIMESTAMP = 'timestamp'


LOGGER_PATIENT_ID_NOT_FOUND = "Patient ID not found."
PARAM_UNAVAILABLE = {"message": "Required parameter is not available"}
INVALID_OBJECT_ID = {"message": "Invalid object id is provided"}
DATA_NOT_EXISTS = {
    "message": " entry does not exist against provided object id "
}
COLLECTION = "collection" 




OCR_CHARTS_STATEHISTORY_ASSIGNEE = '$ocr_charts.stateHistory.assignee'
OCR_CHARTS_STATEHISTORY_STATE = '$ocr_charts.stateHistory.state'

OCR_CHARTS_STATEHISTORY_ASSIGNED_DATE = '$ocr_charts.stateHistory.assignedDate'
PAGES = 'pdfPages'
LABEL = 'label'
IGNORE_STATES = ['Accepted']
