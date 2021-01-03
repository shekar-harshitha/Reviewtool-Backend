# -*- coding: utf-8 -*-
"""v2.reporting.constants.py

This module contains contents for the reporting package.
"""

# API layer constants
REPORTING_V2 = 'reporting_v2'

# model layer constants
REPORTING_COLLECTION = "reporting"
ENCOUNTER_ID = "encounter_id"
ICD_CODE = "icd_code"

# service level helpers
upsert_patient_fields = (
    "patient_name",
    "patient_name_page",
    "patient_date_of_birth",
    "patient_date_of_birth_page",
    "patient_provider_name",
    "patient_provider_name_page",
    "patient_provider_credential",
    "patient_provider_credential_page",
    "patient_provider_signature",
    "patient_provider_signature_page",
    "patient_dos",
    "patient_dos_page",
)

upsert_icd_data = (
    "hcc_found",
    "icd_code",
    "icd_code_page",
    "hhs_cc",
)
