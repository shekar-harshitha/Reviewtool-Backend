# -*- coding: utf-8 -*-
"""app.label.aws_constants.py

This module contains contents for the label package.
"""
from typing import Final

# API layer constants
ATTESTATION_V2 = 'attestation_v2'


# Response Envelopes
ATTESTATION = "attestation"

# model layer constants
ATTESTATION_COLLECTION = "attestation"
USER_ID = "user_id"
ENTITY_ID = "entity_id"
ASSIGNED_TO_ID = "assigned_to_id"
PHASE = "phase"
TYPE = "type"
COMMENT = "comment"
REJECT_VALIDATION_TYPE = "Reject Validation"
REJECT_TYPE = "Reject"
SOFT_REJECT_TYPE = "Soft Reject"
REINSTATE_TYPE = "Reinstate"
IDS = [
    USER_ID,
    ENTITY_ID,
    ASSIGNED_TO_ID,
]


class AttestationTypes:
    SOFT_REJECT: Final = 'Soft Reject'
    OCR_FAILURE: Final = 'OCR Failure'


class AttestationPhases:
    class OCRFailurePhases:
        FAILED: Final = 'Failed'
        REPROCESS: Final = 'Reprocess'
        REJECT: Final = 'Reject'
    OCR_FAILURE_PHASES: OCRFailurePhases = OCRFailurePhases

class SoftRejectReasons:
    ILLEGIBLE: Final = 'Illegible'
    HANDWRITING: Final = 'Handwriting'
    MULTIPLE_PATIENTS: Final = 'Multiple Patients'
    ENCOUNTER_BOUNDARIES: Final = 'Encounter Boundaries'
    OTHER: Final = 'Other'
