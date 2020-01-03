# nopep8
# flake8: noqa
PATIENT_ID_NOT_FOUND = {"message": "patient_id does not exist in the system"}

ATTRIBUTE = "attribute"
VALUE = "value"
ATTESTATION = "attestation"
ATTESTATION_ATTRIBUTE = "attestationAttribute"
ATTESTATIONS = "attestations"
ATTESTATION_NO = "attestationNo"
USER_ID = "userId"
STATUS = "status"
NO = "no"
TAG = "tag"
IS_ENCOUNTERS_ATTESTED = "isEncountersAttested"
NOT_FOUND = " not found"
ERROR = "Error"
INVALID_PARAMETERS = {"error": "Parameter values are invalid"}
TIME_STAMP_MONGO_KEY = "timestamp"
ENCOUNTER_INVALID = {"error": "Invalid Encounter ID."}

CUSTOMER_ID = "customerId"
CUSTOMER_NAME = "customerName"
UPLOAD_DATE = "uploadDate"
YEAR = "year"
CUST_ID = "custID"
PATIENTS = "patients"
GLOBAL_METADATA_ID = "globalMetadataID"

PATIENT_NAME = 'patientName'
DOB = 'dob'
DATE_OF_BIRTH = 'dateOfBirth'
PROVIDER = 'provider'
PROVIDER_CRED = 'providerCred'

ENCOUNTER_OBJECT_ID = "encounterObjectId"
DOS = "dos"
DATE_OF_SERVICE = "dateOfService"

LOGGER_INVALID_PARAMS = "Invalid parameter values."
LOGGER_PATIENT_ID_NOT_FOUND = "Patient ID is not found."
LOGGER_ENCOUNTER_ID_NOT_FOUND = "Encounter ID not found."
ENCOUNTER_ID_NOT_FOUND = {"message": "Encounter ID not found."}

ATTESTATION_UPDATED_SUCCESSFULLY = "attestation updated successfully"

# controller
BLUEPRINT_NAME = "encounter"

# views
REQUEST_BODY_EMPTY = {"message": "Request body is empty"}
INVALID_PATIENT_OBJECT_ID = {"message": "Invalid patient object id is provided"}
INVALID_PAGE_OBJECT_ID = {"message": "Invalid page object id is provided"}
INVALID_ENCOUNTER_OBJECT_ID = {"message": "Invalid encounter object id is provided"}

PATIENT_DATA_NOT_EXIST = {
    "message": "Patient entry does not exist against provided patient object id"
}
ENCOUNTER_DATA_NOT_EXIST = {
    "message": "Encounter entry does not exist against provided encounter object id "
}
INVALID_USER_OBJECT_ID = {"message": "Invalid user object id is provided"}
INVALID_STATE_OBJECT_ID = {"message": "Invalid state object id is provided"}
USER_DATA_NOT_EXIST = {
    "message": "User entry does not exist against provided user object id "
}
STATE_DATA_NOT_EXIST = {
    "message": "State entry does not exist against provided state/workflow object id "
}

PAGE_ENTRY_NOT_EXIST = {
    "message": "Page entry does not exist against " "provided page object id "
}
ENCOUNTER_ENTRY_NOT_CREATED = {"message": "Encounter entry is not created"}
ENCOUNTER_ENTRY_CREATED = {"message": "Encounter entry upserted"}
GET_MAX_DOS_BOUNDARY_RESPONSE = {
    "message": "Last DOS boundary number returned successfully."
}
FAILED_TO_INSERT_IN_DB = {
    "message": "Failed to Insert record in database. Please check the logs for more information."
}
DOS_BOUNDARY_ID = "dosBoundaryId"
START_PAGE_ID = "startPageId"
PATIENT_MSID = "patientMSID"
POSITIONS_LIST = "positions"
SET_FUNCTION = "$set"
ENCOUNTER_ID = "encounterId"
BOUNDARY_NUMBER = "boundaryNumber"
ENCOUNTER_END_PAGE_NOT_ADDED = {"message": "Encounter end page entry is not created"}
ENCOUNTER_DOS_NOT_ADDED = {"message": "Encounter dos entry is not created"}
ENCOUNTER_DOS_ADDED = {"message": "Encounter dos entry is updated"}
ENCOUNTER_END_PAGE_UPDATED = {"message": "Encounter end page entry is updated"}
END_PAGE_ID = "endPageId"
POSITION_END_PAGE = "positions.endPageId"

INVALID_OBJECT_ID = "Invalid object id"
ENTRY_NOT_EXIST = "Entry does not exist in collection"
ICDS_ID = "icds._id"
ENCOUNTER_ID_DELETED = {"Encounter_id": "deleted"}
ENCOUNTER_ID_NOT_EXIST = {"Error": "Encounter_id or Encounter_icd_id does not exist"}
INVALID_OBJECT_ID = 'Invalid object id'
ENTRY_NOT_EXIST = 'Entry does not exist in collection'
ICDS_ID = 'icds._id'
ENCOUNTER_ID_DELETED = {'Encounter_id': 'deleted'}
ENCOUNTER_ID_NOT_EXIST = {'Error': 'Encounter_id or Encounter_icd_id does not '
                                   'exist'}
DOS_BOUNDARY_CLOSING_TAG = '</dosboundary>'
DOS_BOUNDARY_OPENING_TAG_START = '<dosboundary id="'
DOS_BOUNDARY_OPENING_TAG_END = '">'

PROPERTIES_EMPTY = {'message': 'properties to delete dos boundary tags from '
                               'text is empty'}
TEXT_DELETION_ERROR = {'message': 'unable to delete dos boundary tags from '
                                  'text.'}
INVALID_PAGE = 'invalid page id is in encounter entry'
INVALID_END_PAGE = 'invalid end page id is provided'
ERROR_REMOVING_BOUNDARY = 'error occured while removing dos boundary tags'
PATIENT_ATTRIBUTES_INVALID = "Invalid attributes"
ERROR_ADDING_PAGE_ENTRY = 'error occured while adding page entry'
ERROR_UPDATING_PATIENT_PAGE_ID = 'error occured while updating page id of ' \
                                 'patient collection'
RECORD_CONTENT = 'recordContent'
PAGE_ID = 'pageId'
PAGE_NUMBER = 'page'
PAGE_TEXT = 'pageText'
PAGES = 'pages'
PAGE_VALUE_NOT_FOUND = 'page value does not exist in patient entry'
EMPTY_PROPERTIES = 'There are no key value pairs in mongo document'
EMPTY_STRING = ''
# models
ENCOUNTER_ATTESTATION = "attestation"
ENCOUNTER_ATTESTATION = 'attestation'
PATIENT_PAGE_ID = 'recordContent.pageId'
PATIENT_PAGE_NUMBER = 'recordContent.page'

# Log
LOG_ENCOUNTER_RETRIEVED = "successfully retrieved patient encounters"
LOG_ATTESTATION_RETRIEVED = "successfully retrieved encounter attestations"
