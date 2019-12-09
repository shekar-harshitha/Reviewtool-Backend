# WorkFlowManagementView Constants
REQUEST_BODY_EMPTY = {"error": "Request Body is empty"}
USER_ID_NOT_FOUND = {"error": "Request body does not contain user ID."}
STATE_FOUND = {"error": "Request body does not contain state."}
ASSIGNED_DATE_NOT_FOUND = {"error": "Request body does not contain Assigned Date."}
PATIENT_ID_NOT_FOUND = {"error": "Request body does not contain patient ID."}
# YEAR_NOT_FOUND = {"error": "Request body does not contain Year."}
INVALID_PARAMETERS = {"error": "Parameter values are invalid"}
ERROR = "error"
NOT_FOUND = " not found"

USER_ID = "userId"
STATE = "state"
ASSIGNEE = "assignee"
ASSIGNED_DATE = "assigned_date"
PATIENT_ID = "patientId"
PATIENT_ID2 = "patientID"
PATIENT_MSID = "patientMSID"
STATEHISTORY_STATE = "stateHistory.state"
STATEHISTORY_TIMESTAMP = "stateHistory.Timestamp"
STATEHISTORY_SET_ASSIGNEE = "stateHistory.$.assignee"
STATEHISTORY_SET_ASSIGNED_DATE = "stateHistory.$.assignedDate"
ASSIGNED_DATE2 = "assignedDate"
STATEHISTORY_SET_TIMESTAMP = "stateHistory.$.Timestamp"
# YEAR = "patients"
TIME_STAMP = "time_stamp"
TIME_STAMP2 = "timestamp"
MESSAGE = "message"
STATEHISTORY = "stateHistory"
COMMENT = "comment"
COMMENTS = "comments"

MONGO_ID = "_id"

PATIENT_OR_STATE_INVALID = {"error": "Invalid Patient ID or State."}
PATIENT_INVALID = {"error": "Invalid Patient ID."}
NO_DOC_UPDATED = {"message": "Same value passed, Updated with same value as it was."}


TOKEN = "token"
TOKEN_EXPIRE_DELTA = "TOKEN_EXPIRE_DELTA"
TOKEN_EXPIRY_MINUTES = "token_expiration"


ERROR = 'Error'
ERROR_MESSAGE_SERVICE = "Could not update the assignee. SERVICE ERROR: "
ERROR_MESSAGE_KEY = "Could not find the requested configuration value. KEY ERROR: "
