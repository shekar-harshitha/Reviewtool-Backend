# -*- coding: utf-8 -*-
"""app.medical_record_status.aws_constants.py

This module contains contents for the medical record package.
"""
from typing import Final


# API layer constants
MEDICAL_RECORD_STATUS_V2 = "medical_record_status_v2"


# Service Layer constants
DEFAULT_REJECT_REASON = ""


# model layer constants
MEDICAL_RECORD_STATUS_COLLECTION = "patientRecordStatus"
STATE_HISTORY = "state_history"
MEDICAL_RECORD_ID = "medical_record_id"


class StateHistorySchema:
    assignee: Final = 'assignee'
    state: Final = 'state'
    time_stamp: Final = 'time_stamp'
