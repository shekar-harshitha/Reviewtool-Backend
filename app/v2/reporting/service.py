# -*- coding: utf-8 -*-
"""v2.reporting.service.py

This module contains the business logic for reporting
"""
from dataclasses import dataclass, field, asdict
from typing import List

from v2.errors import EntityNotFound
from v2.reporting import reporting_v2_logger
from v2.reporting.constants import upsert_patient_fields, upsert_icd_data
from v2.reporting.models import (
    get_report_entry_daos_by_encounter_id,
    get_report_entry_doa_by_id,
    update_report_entry_dao,
    save_encounter_report_entry_dao,
    get_report_entry_daos_by_encounter_id_and_icd_code
)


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
    _id: str = field(default=None)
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


def save_encounter_patient_report_entry(
    encounter_id: str,
    status,
    **kwargs
) -> dict:
    """Save reporting entry data for Encounter

    - Validate Encounter id
    - Get MR and Batch id from MR.
    - Validate Status in kwargs.
    - Check reporting collection for encounter icd_code pair
    - upsert

    Args:
        encounter_id: Encounter id
        icd_code: icd code found
        status:
        **kwargs: ReportEntry meta data

    Returns:
        ReportEntry
    """
    from v2.medical_record.service import get_medical_record_by_id
    from v2.encounter.service import get_encounter_by_id

    encounter = get_encounter_by_id(encounter_id)
    medical_record = get_medical_record_by_id(encounter.medical_record_id)
    batch_id = medical_record.batch_id

    report_rows = get_report_entry_by_encounter_id(
        encounter._id,
        return_raw=True,
        raise_exception=False
    )
    updated_report = generate_report_entry(
        file_name=medical_record.medical_record_name,
        batch_id=batch_id,
        medical_record_id=medical_record._id,
        encounter_id=encounter._id,
        status=status,
        **kwargs,
    )
    if report_rows:
        # update current entry
        created_report = update_encounter_report_entry_patient_data(updated_report, report_rows)[0]
    else:
        # create an entry
        created_report = create_encounter_report_entry(
            **asdict(updated_report)
        )

    return asdict(created_report)


def save_encounter_report_icd_entry(
    encounter_id: str,
    icd_code: str,
    status,
    **kwargs
) -> dict:
    """Save reporting entry data for Encounter

    - Validate Encounter id
    - Get MR and Batch id from MR.
    - Validate Status in kwargs.
    - Check reporting collection for encounter icd_code pair
    - upsert

    Args:
        encounter_id: Encounter id
        icd_code: icd code found
        status:
        **kwargs: ReportEntry meta data

    Returns:
        ReportEntry
    """
    from v2.medical_record.service import get_medical_record_by_id
    from v2.encounter.service import get_encounter_by_id

    encounter = get_encounter_by_id(encounter_id)
    medical_record = get_medical_record_by_id(encounter.medical_record_id)
    batch_id = medical_record.batch_id

    report_row = get_report_entry_by_encounter_id_and_icd_code(
        encounter._id,
        icd_code,
        return_raw=True,
        raise_exception=False
    )
    updated_report = generate_report_entry(
        file_name=medical_record.medical_record_name,
        batch_id=batch_id,
        medical_record_id=medical_record._id,
        encounter_id=encounter._id,
        status=status,
        icd_code=icd_code,
        **kwargs,
    )
    if report_row:
        # update current entry
        created_report = update_encounter_report_entry_icd_data(updated_report, report_row)
    else:
        # create an entry
        created_report = create_encounter_report_entry(
            **asdict(updated_report)
        )

    return asdict(created_report)


def create_encounter_report_entry(
    encounter_id: str,
    icd_code: str,
    status,
    **kwargs
) -> ReportEntry or dict:
    """Create ReportEntry in database

    Args:
        encounter_id: Encounter id
        icd_code: icd code found
        status: status for entry
        **kwargs: ReportEntry meta data

    Returns:
        ReportEntry
    """
    raw_report_encounter_id = save_encounter_report_entry_dao(
        encounter_id,
        icd_code,
        status,
        **kwargs
    )

    report_entry = get_report_entry_by_id(raw_report_encounter_id)

    return report_entry


def get_report_entry_by_encounter_id(
    encounter_id: str,
    return_raw: bool = False,
    raise_exception: bool = True
) -> List[ReportEntry or dict] or None:
    """Get Report Entry for given Encounter id and ICD code.

    Args:
        encounter_id: Encounter id
        icd_code: icd Code
        return_raw: should return as raw ReportEntry
        raise_exception: should raise exception

    Returns:
        ReportEntry
    """
    raw_report_entries = get_report_entry_daos_by_encounter_id(encounter_id)
    reports_for_encounter = [
        generate_report_entry(**raw_report_entry) for raw_report_entry in raw_report_entries
    ]
    if not reports_for_encounter:
        message = (
            f"ReportEntry with encounter_id:{encounter_id} does not exist"
        )
        if raise_exception:
            reporting_v2_logger.exception(message)
            raise Exception(message)
        else:
            reporting_v2_logger.warning(message)
            return None

    if return_raw:
        return [
            asdict(report_entry) for report_entry in reports_for_encounter
        ]

    return reports_for_encounter


def get_report_entry_by_encounter_id_and_icd_code(
    encounter_id: str,
    icd_code: str,
    return_raw: bool = False,
    raise_exception: bool = True
) -> ReportEntry or dict or None:
    """Get Report Entry for given Encounter id and ICD code.

    Args:
        encounter_id: Encounter id
        icd_code: icd Code
        return_raw: should return as raw ReportEntry
        raise_exception: should raise exception

    Returns:
        ReportEntry
    """
    raw_report_entry = get_report_entry_daos_by_encounter_id_and_icd_code(encounter_id, icd_code)
    if not raw_report_entry:
        message = (
            f"ReportEntry with encounter_id:{encounter_id} and icd_code:{icd_code} does not exist"
        )
        if raise_exception:
            reporting_v2_logger.exception(message)
            raise Exception(message)
        else:
            reporting_v2_logger.warning(message)
            return None

    if return_raw:
        return raw_report_entry

    return generate_report_entry(raw_report_entry)


def get_report_entry_by_id(
    report_entry_id: str,
    return_raw: bool = False
) -> ReportEntry or dict:
    """Get MedicalRecordStatus DAO by MedicalRecordStatus id.

    Args:
        report_entry_id: ReportEntry id
        return_raw: should be returned as raw ReportEntry

    Returns:
        ReportEntry
    """
    report_entry_raw = get_report_entry_doa_by_id(report_entry_id)
    if not report_entry_raw:
        raise Exception(f"ReportEntry id:{report_entry_id} does not exist")

    report_entry = generate_report_entry(**report_entry_raw)
    if return_raw:
        return asdict(report_entry)

    return report_entry


def update_encounter_report_entry_patient_data(
    report_entry: ReportEntry,
    rows: list
) -> List[ReportEntry]:
    """Update Report Entry in Data base"""
    raw_report_entry = asdict(report_entry)

    updated_rows = []
    updated_data = {k: raw_report_entry[k] for k in upsert_patient_fields}
    for row in rows:
        update_report_entry = {
            **row, **updated_data, "_id": row["_id"], "status": raw_report_entry["status"]
        }
        report_entry_id = update_report_entry_dao(
            update_report_entry
        )

        if report_entry_id:
            updated_rows.append(get_report_entry_by_id(report_entry_id))
        else:
            raise EntityNotFound(f"ReportEntry id:{row['_id']} does not exist")

    return updated_rows


def update_encounter_report_entry_icd_data(
    report_entry: ReportEntry,
    row: dict
) -> List[ReportEntry]:
    """Update Report Entry in Data base"""
    raw_report_entry = asdict(report_entry)

    updated_data = {k: raw_report_entry[k] for k in upsert_icd_data}
    update_report_entry = {
        **row, **updated_data, "_id": row["_id"], "status": raw_report_entry["status"]
    }
    report_entry_id = update_report_entry_dao(
        update_report_entry
    )

    return get_report_entry_by_id(report_entry_id)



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
        bool
    """
    pass
