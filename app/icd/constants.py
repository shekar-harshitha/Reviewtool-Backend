"""
These constants are for ICD related APIs
"""

# controller
BLUEPRINT_NAME = 'icd'

# view
ICD = "icd"
CONFIDENCE = "confidence"
UNABLE_TO_ADD_ICD = "Unable to add ICD code"
ICD_CODE_ADDED = "ICD Code added successfully"
ICD_CODES_GET_SUCCESS = "ICD Codes fetched successfully"
UNABLE_TO_DELETE_ICD_CODE = "Unable to delete ICD code"
ICD_CODE_DELETED = "ICD Code deleted successfully"
# view and model
ICDS = "icds"

MONGO_UPDATED = "updatedExisting"

# test
ADD_ICD_TEST_PAYLOAD = {
    'icd': 'E09.44',
    'hcc': 'HCC09.44',
    'rxhcc': 'RXHCC09.44'
}
