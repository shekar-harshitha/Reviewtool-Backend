'''
Constants for workflow workflow_microservice
'''
from typing import Final


ERROR = "error"
LABEL_NOT_FOUND = " label not found "
INTERNAL_ERROR = "Internal Server Error"
LABEL = 'label'
MONGO_ID = "_id"
WORKFLOW_OBJECT_ID = 'workflow_object_id'

# Workflow status
NEW = "New"
IN_PROGRESS = "In Progress"
COMPLETE = "Complete"
DELETED = "Deleted"
SUBMITTED = "Submitted"
OCR_IN_PROGRESS = "OCR in Progress"
OCR_FAILURE = "OCR Failure"
REJECTED = "Rejected"
SOFT_REJECT = "Soft Reject"
WAITING_FOR_VR = "Waiting for VR"
VISIT_RECOGNITION_IN_PROGRESS = "Visit Recognition in Progress"
VISIT_RECOGNITION_COMPLETE = "Visit Recognition Complete"
WAITING_FOR_VR_VALIDATION = "Waiting for VR Validation"
VR_VALIDATION_IN_PROGRESS = "VR Validation in Progress"
VR_VALIDATION_COMPLETE = "VR Validation Complete"
WAITING_FOR_ICD_EXTRACTION = "Waiting for ICD Extraction"
ICD_EXTRACTION_IN_PROGRESS = "ICD Extraction in Progress"
ICD_EXTRACTION_COMPLETE = "ICD Extraction Complete"
WAITING_FOR_FINAL_REVIEW = "Waiting for Final Review"
FINAL_REVIEW_IN_PROGRESS = "Final Review in Progress"
FINAL_REVIEW_COMPLETE = "Final Review Complete"

VALID_WORKFLOW_STATUS = [
    NEW,
    IN_PROGRESS,
    COMPLETE,
    DELETED,
    SUBMITTED,
    OCR_IN_PROGRESS,
    OCR_FAILURE,
    REJECTED,
    SOFT_REJECT,
    WAITING_FOR_VR,
    VISIT_RECOGNITION_IN_PROGRESS,
    VISIT_RECOGNITION_COMPLETE,
    WAITING_FOR_VR_VALIDATION,
    VR_VALIDATION_IN_PROGRESS,
    VR_VALIDATION_COMPLETE,
    WAITING_FOR_ICD_EXTRACTION,
    ICD_EXTRACTION_IN_PROGRESS,
    ICD_EXTRACTION_COMPLETE,
    WAITING_FOR_FINAL_REVIEW,
    FINAL_REVIEW_IN_PROGRESS,
    FINAL_REVIEW_COMPLETE,
]

VALID_VR_VALIDATION_STATUS = [
    WAITING_FOR_VR_VALIDATION,
    VR_VALIDATION_IN_PROGRESS,
    VR_VALIDATION_COMPLETE,
]

VALID_FINAL_REVIEW_STATUS = [
    WAITING_FOR_FINAL_REVIEW,
    FINAL_REVIEW_IN_PROGRESS,
    FINAL_REVIEW_COMPLETE,
]


class WorkflowLabels:
    REJECTED: Final = "Rejected"
    NEW: Final = "New"
    SOFT_REJECT: Final = "Soft Reject"
    DELETED: Final = "Deleted"
    COMPLETE: Final = "Complete"
    VR_VALIDATION_COMPLETE: Final = "VR Validation Complete"
    OCR_FAILURE: Final = "OCR Failure"
    OCR_IN_PROGRESS: Final = "OCR in Progress"
    WAITING_FOR_VR_VALIDATION: Final = 'Waiting for VR Validation'
