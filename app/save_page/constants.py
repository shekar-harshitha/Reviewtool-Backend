REQUEST_BODY_EMPTY = {"message": "Request Body is empty"}
PATIENT_ATTRIBUTES_INVALID = {"message": "Invalid attributes"}
PATIENT_DATA_ADDED = {'message': "patient data added"}
UPDATE_ERROR = {'message': 'error updating page id '}
SUCCESS_MESSAGE = {'message': 'page id updated successfully. New entry added '
                              'to edit history'}
LOCAL_METADATA_ATTRIBUTE_NOT_FOUND = {'message':
                                      'local metadata attribute not found in '
                                      'patient entry'}
ERROR = "error"
NOT_FOUND = " not found"
MONGO_ID = '_id'

PAGE_NUMBER = 'pageNumber'
YEAR = 'year'
TIME_STAMP = 'timeStamp'
PAGE_TEXT = 'pageText'
PAGE_ID = 'pageId'
CONTENT = 'content'

PATIENT_RECORD_LIST = 'recordContent'

AGGREGATE_UNWIND = '$unwind'
AGGREGATE_RECORD_CONTENT = '$recordContent'
AGGREGATE_MATCH = '$match'
RECORD_CONTENT_PAGE = 'recordContent.page'
AGGREGATE_PROJECT = '$project'

AGGREGATE_RECORD_PAGE_ID = '$recordContent.pageId'

PATIENT_OBJECT_ID_KEY = '_id'
RECORD_CONTENT_PAGE_ID_KEY = 'recordContent.pageId'
UPDATE_SET = '$set'
RECORD_CONTENT_PAGE_ID_FIELD = 'recordContent.$.pageId'
UPDATE_ADD_TO_SET = '$addToSet'
RECORD_CONTENT_EDIT_HISTORY_FIELD = 'recordContent.$.editHistory'
SERVICE_KEY = 'service'
SERVICE_REVIEW_TOOL = 'Review Tool'
VALUE_KEY = 'value'
TIME_STAMP = 'timeStamp'
INDEX = 0

PATIENT_NAME = 'patientName'

# Log messages
ENCOUNTER_INITIALIZED = 'Encounter intialized.'
ENCOUNTER_REFERENCE_CHECK = 'Checking encounter reference.'
ENCOUNTER_INIT_FAILED = 'Initialize encounter failed.'
POSTITION_END_PAGE_UPDATED = 'End page postition updated.'
POSTITION_END_PAGE_ALREADY_EXISTS = 'End page is larger than current page. Not updated.' # noqa
ADDED_DOS_VALUE = 'Adding DOS value to the encounter.'
GETTING_ICD_CODES = 'Retrieving ICD codes.'
SOFT_DELETING_ICDS = 'Soft deleting ICD code:'
ADDED_CODE_VALUES = 'Adding codes (icd, hcc, rxhcc) to the encounter.'
ADDED_PATIENT_NAME = 'Patient name added to the encounter.'
ADDED_PATIENT_DOB = 'Patient DOB added to the encounter.'
ADDED_PROVIDER = 'Provider added to the encounter.'
ERROR_LOGGER_MESSAGE_POSITIONS_LIST = "pages list not updated against the " \
                                      "patient id"

FINDING_ENCOUNTER = 'Finding encounter to resolve...'
RETRIEVING_TAGS_PER_PAGE = 'Retrieving tags per page...'
SORTING_PAGES = 'Sorting pages...'
LOOPING_PAGES = 'Looping through pages to find tags...'

PATNAME_FOUND = 'patientName resolved...'
DOB_FOUND = 'dob resolved...'
PROVIDER_FOUND = 'providerCred resolved...'
DOS_FOUND = 'dos resolved...'
ALL_FOUND = 'All tags resolved...'

REVIEW_TOOL_CONFIGURATION_SERVICE_NAME = 'ReviewTool'
LOCAL_METADATA_KEY = 'localMetadataID'
