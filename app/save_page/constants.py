REQUEST_BODY_EMPTY = {"message": "Request Body is empty"}
PATIENT_ATTRIBUTES_INVALID = {"message": "Invalid attributes"}
PATIENT_DATA_ADDED = {'message': "patient data added"}
UPDATE_ERROR = {'message': 'error updating page id '}
SUCCESS_MESSAGE = {'message': 'page id updated successfully. New entry added '
                              'to edit history'}

ERROR = "error"
NOT_FOUND = " not found"
MONGO_ID = '_id'

PATIENT_COLLECTION = 'patients'
PAGE_COLLECTION = 'pages'

PATIENT_ID = "patientId"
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
