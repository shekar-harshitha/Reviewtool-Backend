GLOBAL_METADATA_ID = "globalMetadataID"
LOCAL_METADATA_ID = "localMetadataID"
PATIENT_ID = "patientID"
YEAR = "year"
S3_URL = "s3Url"
REQUEST_BODY_EMPTY = {"error": "Request Body is empty"}

GLOBAL_ENTRY_INVALID = {"error": "Invalid Global Metadata ID."}
LOCAL_ENTRY_INVALID = {"error": "Invalid Local Metadata ID."}
PATIENT_ATTRIBUTES_INVALID = {"error": "Invalid attributes"}
LOCAL_UPDATE_FAILED = {"error": "local metadata update failed"}
GLOBAL_UPDATE_FAILED = {"error": "global metadata update failed"}
PATIENT_STATUS_FAILED = {"error": "patient record status update failed"}


GLOBAL_PATIENT_LIST = 'Patients'
PATIENT_OBJECT_ID = 'PatientObjectId'

EMPTY_STRING = ''
ERROR_SIGNING_URL = 'Unable to generate signed url'
ERROR_INVALID_PATIENT_ID = 'Invalid Patient ID'
REQUEST_TYPE_GET_OBJECT = 'get_object'
FUNCTION_PARAM_S3 = 's3'
FUNCTION_PARAM_SIGV4 = 's3v4'
FUNCTION_PARAM_BUCKET = 'Bucket'
FUNCTION_PARAM_KEY = 'Key'
RESP_PARAM_S3_URL = 's3SignedPDFUrl'
RESP_PARAM_MESSAGE = 'message'
RESP_PARAM_STATUS = 'status'
SUCCESS_MESSAGE = 'Signed URL successfully generated'
PROVIDER_AWS = 'AWS'
PROVIDER_AZURE = 'AZURE'
SIGNED_URL_KEY = "s3Url"
INVALID_PARAMETERS = "Parameter is not valid."
FILE_NOT_FOUND = "File not found against given parameters."
SIGNED_URL_NOT_FOUND = "Unable to get signed URL."
INTERNAL_ERROR_FOUND = "Internal error occured."
REGULAR_EXPRESSION_TO_FIND_S3_BUCKET = "https://(.*).s3.amazonaws.com"
REGULAR_EXPRESSION_TO_FIND_S3_KEY = "s3.amazonaws.com/(.*)"

ERROR = "error"
NOT_FOUND = " not found"
MONGO_ID = '_id'
PAGE_NOT_FOUND = {'error': 'page not found'}
PAGE_NUMBER = 'pageNumber'


RECORDCONTENT = 'recordContent'
RECORDCONTENT_PAGE = 'recordContent.page'
RECORDCONTENT_EDITHISTORY = 'recordContent.editHistory'
RECORDCONTENT_EDITHISTORY_DELETED = 'recordContent.editHistory.deleted'
RECORDCONTENT_EDITHISTORY_TIMESTAMP = 'recordContent.editHistory.timeStamp'
RECORDCONTENT_PAGEID = 'recordContent.pageId'
RECORDCONTENT_EDITHISTORY_VALUE = 'recordContent.editHistory.value'
RECORDCONTENT_EDITHISTORY_SERVICE = 'recordContent.editHistory.service'
CURRENT_PAGE_ID = 'current_page_id'
HISTORY_PAGE_ID = 'history_page_id'
SERVICE = 'service'
PAGEID = 'pageId'
RECORDCONTENT_EDITHISTORY_ELE2_VALUE = 'recordContent.$.editHistory.$[ele2].value'
RECORDCONTENT_EDITHISTORY_ELE2_SERVICE = 'recordContent.$.editHistory.$[ele2].service'
RECORDCONTENT_EDITHISTORY_ELE2_TIMESTAMP = 'recordContent.$.editHistory.$[ele2].timeStamp'
RECORDCONTENT_EDITHISTORY_ELE2_DELETED = 'recordContent.$.editHistory.$[ele2].deleted'
ELE2_VALUE = 'ele2.value'
VALUE = 'value'
DELETED = "deleted"
TIMESTAMP = "timestamp"
_ID = '_id'
FIND_PAGE_ID = 'find_page_id'
EDITHISTORY = 'editHistory'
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
IS_OCR_PERFORMED = 'is_ocr_performed'

PATIENT_ALREADY_EXIST = 'patient record already exist'
