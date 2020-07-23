"""
These constants are for ICD related APIs
"""

# controller
BLUEPRINT_NAME = 'mapping'
MAPPING_NOT_FOUND = 'unable to fetch mapping_id for given type and year'
ICD_NOT_FOUND_IN_MAPPING = 'unable to find the ICD inside mapping'
MAPPING_GET_SUCCESS = 'mapping fetched successfully'
FILE_UPLOAD_SUCCESS = 'file uploaded successfully'
FILE_UPLOAD_FAILURE = 'file uploaded Failed'
MAPPING_ADD_SUCCESS = 'mapping added successfully'
MAPPING_ENTRY_NOT_CREATED = 'ModelMapping Entry could not be created successfully'
MAPPING_GET_ICD_VALUES_SUCCESS = 'ICD found and values populated successfully'
YEAR = 'year'
MODEL = 'model_type'
VALID_FROM = 'valid_from'
VALID_TO = 'valid_until'
ICD = "icd"
ICDS = 'ICDs'
ICD_RESPONSE = 'icd_codes'
ACTIVE = 'active'
TRUE = True
FALSE = False
UPLOAD_FOLDER = ''
ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'csv'}
INVALID_PARAMETERS = {"error": "Parameter values are invalid"}
REQUEST_BODY_EMPTY = 'Request Body is empty'
HEADING_ROW = 0
DATA_ROW_START = 1
ICD_VALS_HCC = "hcc"
ICD_VALS_RXHCC = "rxhcc"
ICD_VALS_PACE = "pace"
ICD_VALS_ESRD = "esrd"
ICD_MAPPING_HEADING = "Diagnosis Code"
