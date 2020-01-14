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

EMPTY_STRING = ''
ERROR_SIGNING_URL = 'Unable to generate signed url'
ERROR_INVALID_PATIENT_ID = 'Invalid Patient ID'
REQUEST_TYPE_GET_OBJECT = 'get_object'
FUNCTION_PARAM_S3 = 's3'
FUNCTION_PARAM_SIGV4 = 's3v4'
FUNCTION_PARAM_BUCKET = 'Bucket'
FUNCTION_PARAM_KEY = 'Key'
RESP_PARAM_S3_URL = 's3SignedPDFUrl'
PROVIDER_AWS = 'AWS'
PROVIDER_AZURE = 'AZURE'
SIGNED_URL_KEY = "s3Url"
FILE_NOT_FOUND = "File not found against given parameters."
INTERNAL_ERROR_FOUND = "Internal error occured."
REGULAR_EXPRESSION_TO_FIND_S3_KEY = "(.*)"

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

LOOKUP = '$lookup'
LOCALFIELD = 'localField'
FORIEGN_FILED = 'foreignField'
OCR_CHARTS = 'ocr_charts'
MONGO_ID = '_id'
PATIENT_MSID = 'patientMSID'
PROJECT = '$project'
OCR_CHARTS_ICDS = 'ocr_charts.icds'
PATH = 'path'
PRESERVENULLANDEMPTYARRAYS = 'preserveNullAndEmptyArrays'
OCR_CHARTS_PATIENTMSID = 'ocr_charts.patientMSID'
OCR_CHARTS_ICDS_DELETED = 'ocr_charts.icds.deleted'
FILENAME = 'File Name'
PAGECOUNT = 'Page Count'
PATIENT_NAME = 'Patient Name'
PATIENT_NAME_MATCH = 'patientName Match'
PATIENT_DOB = 'Patient Dob'
PATIENT_DOB_MATCH = 'patientDob Match'
PROVIDER = 'Provider'
SIG_PRESENT = 'Sig Present Yes/No'
CREDENTIALS_PRESENT = 'Credential Present Yes/No'
DATE_OF_SERVICE = 'Date of Service'
HCC_FOUND = 'HCC Found Yes/No'
ICD_DX_CODE = 'ICD Dx code'
HCC_CATEGORY = 'HCC Category'
STATUS = 'status'
IF_NULL = '$ifNull'
PDF_PAGES = 'pdfPages'
OCR_CHARTS_PATIENTNAME = 'ocr_charts.patientName'
OCR_CHARTS_ATTESTATION_PATIENTNAME = 'ocr_charts.attestation.patientName'
OCR_CHARTS_DOB = 'ocr_charts.dob'
OCR_CHARTS_ATTESTATION_PATIENTDOB = 'ocr_charts.attestation.patientDob'
OCR_CHARTS_PROVIDER = 'ocr_charts.providerCred'
OCR_CHARTS_ATTESTATION_CLINICIANSIGNATURE = 'ocr_charts.attestation.clinicianSignature'
OCR_CHARTS_ATTESTATION_CREDENTIALS = 'ocr_charts.attestation.credentials'
OCR_CHARTS_DOS = 'ocr_charts.dos'
OCR_CHARTS_ATTESTATION_HCCPRESENT = 'ocr_charts.attestation.hccPresent'
OCR_CHARTS_ICDS_ICD = 'ocr_charts.icds.icd'
OCR_CHARTS_ICDS_HCC = 'ocr_charts.icds.hcc'
OCR_CHARTS_ICDS_STATUS = 'ocr_charts.icds.status'
LABEL = 'label'
REJECTED_STAGES_LIST = 'Rejected'
XLSX = '.xlsx'
SHEET = 'Sheet'
TEMP_XLSX = 'TEMP.xlsx'
REPORT_ALREDY_EXIST = {
    'status': 'report already has been generated against patient id'}
NULL = 'null'

NO_RECORD_FOUND = {'message': 'no charts found against patient id'}
SUCCESS = {'message': 'Report has been generated successfully in s3'}
# SUCCESS = 'Success'

REPORTS = '/reports/'
HOME = 'home/'
CUSTOMER_NAME = 'customerName'
ENCOUNTER_ID = 'encounter_id'
DELETED = 'deleted'
OCR_CHARTS_ID = 'ocr_charts._id'
