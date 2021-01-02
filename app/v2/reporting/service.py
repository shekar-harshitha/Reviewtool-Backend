# -*- coding: utf-8 -*-
"""v2.reporting.service.py

This module contains the business logic for reporting
"""
from dataclasses import dataclass, field


@dataclass
class ReportEntry:
    """Report collection service model"""
    batch_id: str
    medical_record_id: str
    encounter_id: str
    status: str
    # output report meta data
    # VR data
    file_name: str
    page_count: str = field(default='')
    patient_name: str = field(default='')
    patient_name_page: str = field(default='')
    patient_date_of_birth: str = field(default='')
    patient_date_of_birth_page: str = field(default='')
    patient_provider_name: str = field(default='')
    patient_provider_name_page: str = field(default='')
    patient_provider_credential: str = field(default='')
    patient_provider_credential_page: str = field(default='')
    patient_provider_signature: str = field(default='')
    patient_provider_signature_page: str = field(default='')
    patient_dos: str = field(default='')
    patient_dos_page: str = field(default='')
    # ICD data
    hcc_found: bool = field(default=False)
    icd_code: str = field(default='')
    icd_code_page: str = field(default='')
    hhs_cc: str = field(default='')


def generate_report_entry(
    batch_id: str,
    medical_record_id: str,
    encounter_id: str,
    status: str,
    **kwargs
) -> ReportEntry:
    """Generate Report collection service model"""
    return ReportEntry(
        batch_id=batch_id,
        medical_record_id=medical_record_id,
        encounter_id=encounter_id,
        status=status,
        **kwargs
    )


def save_encounter_report_entry(
    encounter_id: str,
    **kwargs
) -> dict:
    """Save reporting entry data for Encounter

    - Get MR and Batch id and meta data.
    - Validate Status in kwargs.
    - check **kwargs for report meta data and use for report entry
    - if any output report data present in kwargs upsert entry
    - else fetch data from service output report.

    Args:
        encounter_id:
        **kwargs: ReportEntry meta data

    Returns:

    """
    pass


def delete_encounter_report_entry(
    encounter_id: str
) -> dict:
    """Save reporting entry data for Encounter

    - Get MR and Batch id and meta data.
    - Validate Status in kwargs.
    - check **kwargs for report meta data and use for report entry
    - if any output report data present in kwargs upsert entry
    - else fetch data from service output report.

    Args:
        encounter_id: Encounter id

    Returns:

    """
    pass
