# -*- coding: utf-8 -*-
"""app.reporting.aws_constants.py

This module contains contents for the reporting package.
"""

# API layer constants
from app.models import MONGO_ID

REPORTING_V2 = 'reporting_v2'
REPORT = 'report'
IS_COMPLETE = 'is_complete'
REJECT_REPORT_SENT = 'reject_report_sent'

# Service layer constants
OUTPUT_HEADER = [
    "File Name",
    "Page Count",
    "Patient Name",
    "PtN Page",
    "Patient DOB",
    "PD Page",
    "Provider Name",
    "PrN Page",
    "Provider Credential",
    "Pr Cred Page",
    "Provider Signature",
    "PrSig Page",
    "Date of Service",
    "DOS Page",
    "HCC Found Y/N",
    "ICD Dx Code",
    "ICD Page",
]
COMMERCIAL_OUTPUT_HEADER = [
    *OUTPUT_HEADER,
    'HHS CC Category'
]
MEDICARE_OUTPUT_REPORT = [
    *OUTPUT_HEADER,
    'HCC V21 Category',
    'HCC V22 Category',
    'HCC V23 Category',
    'HCC V24 Category',
    'HCC V05 Category'
]

REJECT_HEADER = [
    "File Name",
    "Page Count",
    "Rationale"
]

# Model layer constants
REPORTING_REJECT_COLLECTION = "reportingReject"
REPORTING_ICD_COLLECTION = "reportingIcd"
REPORTING_VR_COLLECTION = "reportingVr"
MEDICAL_RECORD_ID = "medical_record_id"
BATCH_ID = "batch_id"
ENCOUNTER_ID = "encounter_id"
ICD_CODE = "icd_code"
IDS = [
    MONGO_ID,
    BATCH_ID,
    MEDICAL_RECORD_ID,
    ENCOUNTER_ID,
]
