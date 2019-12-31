"""
These constants are for ICD related APIs
"""

# controller
BLUEPRINT_NAME = 'icd'

# view
DOS = "dos"
ICD_CODE = "icd_code"
DURATION = "duration"
HCC_CODE = "hcc_code"
RXHCC_CODE = "rxhcc_code"
FY = "FY"
FY_OCT = " Oct 1 "
FY_SEP = " - Sep 30 "
ICD = "icd"
HCC = "hcc"
RXHCC = "rxhcc"
CONFIDENCE = "confidence"
DEFAULT_CONFIDENCE = "95"
UNABLE_TO_ADD_ICD = "Unable to add ICD code"
ICD_CODE_ADDED = "ICD Code added successfully"
ICD_CODES_GET_SUCCESS = "ICD Codes fetched successfully"
UNABLE_TO_DELETE_ICD_CODE = "Unable to delete ICD code"
ICD_CODE_DELETED = "ICD Code deleted successfully"
UNABLE_TO_UPDATE_ICD_CODE = "Error updating icd code for requested encounterId and icdId"
ICD_CODE_UPDATED = "ICD code updated successfully"
ERROR = "error"
NOT_FOUND = " not found"
INVALID_DOS_FORMAT = " invalid DOS format provided."
STATUS = "status"
ICD_CODE_STATUS_UPDATED_SUCCESSFULLY = "icd code status updated successfully"
GET_HCC_RXHXX_SUCCESSFULL = "get hcc and rxhcc api executed successfully"
ENCOUNTER_OR_ICD_INVALID = {"error": "Invalid Encounter ID or ICD Object ID."}
ICD_CODE_OR_DURATION_INVALID = {"error": "Invalid ICD code or duration."}
ENCOUTERS_INVALID_ICD_ID = {"error": "Encouters, Invalid ICD ID."}
ERROR_VALUE = "error"
# view and model
ICDS = "icds"

MONGO_UPDATED = "updatedExisting"
