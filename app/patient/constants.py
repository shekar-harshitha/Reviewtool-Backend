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
