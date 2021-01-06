# -*- coding: utf-8 -*-
"""v2.reporting.service.py

This module contains the business logic for reporting
"""
from dataclasses import dataclass, field, asdict
from typing import List

from v2.errors import EntityNotFound
from v2.reporting import reporting_v2_logger
from v2.reporting.models import (
    get_vr_report_entry_dao_by_encounter_id, save_vr_report_entry_dao,
    get_icd_report_entry_dao_by_encounter_id_and_icd_code, get_vr_report_entry_dao_by_id,
    save_icd_report_entry_dao, update_vr_report_entry_dao, update_icd_report_entry_dao,
    get_icd_report_entry_dao_by_encounter_id, get_vr_report_entry_dao_by_medical_record_id,
    get_icd_report_entry_dao_by_medical_record_id, delete_report_entries_daos_for_encounter_id
)


@dataclass
class ICDReportEntry:
    """ICD Report collection service model"""
    batch_id: str
    medical_record_id: str
    encounter_id: str
    status: str
    # output report meta data
    file_name: str
    _id: str = field(default=None)
    hcc_found: bool = field(default=False)
    icd_code: str = field(default='')
    icd_code_page: str = field(default='')
    hhs_cc: str = field(default='')


@dataclass
class VRReportEntry:
    """Visit Recognition Report collection service model"""
    batch_id: str
    medical_record_id: str
    encounter_id: str
    status: str
    # output report meta data
    file_name: str
    _id: str = field(default=None)
    page_count: str = field(default='')
    patient_name: str = field(default='')
    patient_name_page: str = field(default='')
    patient_name_matches: str = field(default='')
    patient_date_of_birth: str = field(default='')
    patient_date_of_birth_page: str = field(default='')
    patient_date_of_birth_matches: str = field(default='')
    patient_provider_name: str = field(default='')
    patient_provider_name_page: str = field(default='')
    patient_provider_credential: str = field(default='')
    patient_provider_credential_page: str = field(default='')
    patient_provider_credential_matches: str = field(default='')
    patient_provider_signature: str = field(default='')
    patient_provider_signature_page: str = field(default='')
    patient_provider_signature_present: str = field(default='')
    patient_dos: str = field(default='')
    patient_dos_page: str = field(default='')


def generate_icd_report_entry(
    batch_id: str,
    medical_record_id: str,
    encounter_id: str,
    status: str,
    **kwargs
) -> ICDReportEntry:
    """Generate Report collection service model"""
    return ICDReportEntry(
        batch_id=batch_id,
        medical_record_id=medical_record_id,
        encounter_id=encounter_id,
        status=status,
        **kwargs
    )


def generate_vr_report_entry(
    batch_id: str,
    medical_record_id: str,
    encounter_id: str,
    status: str,
    **kwargs
) -> VRReportEntry:
    """Generate Report collection service model"""
    return VRReportEntry(
        batch_id=batch_id,
        medical_record_id=medical_record_id,
        encounter_id=encounter_id,
        status=status,
        **kwargs
    )


def create_encounter_patient_report_entry(
    encounter_id: str,
) -> dict:
    """create VR reporting entry data for Encounter

    Args:
        encounter_id: Encounter id

    Returns:
        ReportEntry
    """
    from v2.medical_record.service import get_medical_record_by_id
    from v2.encounter.service import get_encounter_by_id

    encounter = get_encounter_by_id(encounter_id)
    medical_record = get_medical_record_by_id(encounter.medical_record_id)
    batch_id = medical_record.batch_id

    report_row = get_vr_report_entry_by_encounter_id(
        encounter._id,
        raise_exception=False
    )
    if report_row:
        raise Exception(
            f"VR Report Entry already exist for Encounter {encounter_id}"
        )
    else:
        # create an entry
        from v2.encounter.service import get_vr_meta_data
        vr_meta_data = get_vr_meta_data(encounter, medical_record)
        created_report = create_vr_report_entry(encounter_id, "In Progress", **vr_meta_data)

    return asdict(created_report)


def save_encounter_patient_report_entry(
    encounter_id: str,
    status,
    **kwargs
) -> dict:
    """Save reporting entry data for Encounter

    - Validate Encounter id
    - Get MR and Batch id from MR.
    - Validate Status in kwargs.
    - upsert vr data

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

    report_row = get_vr_report_entry_by_encounter_id(
        encounter._id,
        raise_exception=False
    )
    if report_row:
        # update current entry
        updated_report = generate_vr_report_entry(
            _id=report_row._id,
            file_name=medical_record.medical_record_name,
            batch_id=batch_id,
            medical_record_id=medical_record._id,
            encounter_id=encounter._id,
            status=status,
            **kwargs,
        )
        created_report = update_vr_report_entry_data(updated_report)
    else:
        # create an entry
        updated_report = generate_vr_report_entry(
            file_name=medical_record.medical_record_name,
            batch_id=batch_id,
            medical_record_id=medical_record._id,
            encounter_id=encounter._id,
            status=status,
            **kwargs,
        )
        created_report = create_vr_report_entry(
            **asdict(updated_report)
        )

    return asdict(created_report)


def create_encounter_report_icd_entry(
    encounter_id: str,
) -> List:
    """Save ICD reporting entry data for Encounter

    - Validate Encounter id
    - Get MR and Batch id from MR.
    - Validate Status in kwargs.
    - upsert ICD data

    Args:
        encounter_id: Encounter id
        icd_code: icd code found
        status:
        **kwargs: ReportEntry meta data

    Returns:
        ReportEntry
    """
    from v2.medical_record.service import get_medical_record_by_id
    from v2.encounter.service import get_encounter_by_id, get_icd_meta_data

    encounter = get_encounter_by_id(encounter_id)
    medical_record = get_medical_record_by_id(encounter.medical_record_id)
    batch_id = medical_record.batch_id
    icd_codes = get_icd_meta_data(encounter, medical_record)
    created_reports = []
    for icd_code in icd_codes:
        updated_report = generate_icd_report_entry(
            encounter_id=encounter._id,
            status="Complete",
            **icd_code,
        )
        created_reports.append(
            create_icd_report_entry(**asdict(updated_report))
        )

    return created_reports


def save_encounter_report_icd_entry(
    encounter_id: str,
    icd_code: str,
    status,
    **kwargs
) -> dict:
    """Save ICD reporting entry data for Encounter

    - Validate Encounter id
    - Get MR and Batch id from MR.
    - Validate Status in kwargs.
    - upsert ICD data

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

    report_row = get_icd_report_entry_by_encounter_id_and_icd_code(
        encounter._id,
        icd_code,
        return_raw=True,
        raise_exception=False
    )
    if report_row:
        # update current entry
        updated_report = generate_icd_report_entry(
            _id=report_row._id,
            file_name=medical_record.medical_record_name,
            batch_id=batch_id,
            medical_record_id=medical_record._id,
            encounter_id=encounter._id,
            status=status,
            icd_code=icd_code,
            **kwargs,
        )
        created_report = update_icd_report_entry_data(updated_report)
    else:
        # create an entry
        updated_report = generate_vr_report_entry(
            file_name=medical_record.medical_record_name,
            batch_id=batch_id,
            medical_record_id=medical_record._id,
            encounter_id=encounter._id,
            status=status,
            **kwargs,
        )
        created_report = create_icd_report_entry(
            **asdict(updated_report)
        )

    return asdict(created_report)


def create_vr_report_entry(
    encounter_id: str,
    status,
    **kwargs
) -> VRReportEntry:
    """Create VR ReportEntry in database

    Args:
        encounter_id: Encounter id
        status: status for entry
        **kwargs: ReportEntry meta data

    Returns:
        ReportEntry
    """
    raw_report_encounter_id = save_vr_report_entry_dao(
        encounter_id,
        status,
        **kwargs
    )

    report_entry = get_vr_report_entry_by_id(raw_report_encounter_id)

    return report_entry


def create_icd_report_entry(
    encounter_id: str,
    status,
    **kwargs
) -> ICDReportEntry:
    """Create ICD ReportEntry in database

    Args:
        encounter_id: Encounter id
        status: status for entry
        **kwargs: ReportEntry meta data

    Returns:
        ReportEntry
    """
    report_entry = save_icd_report_entry_dao(
        encounter_id,
        status,
        **kwargs
    )

    return generate_icd_report_entry(**report_entry)


def get_vr_report_entry_by_encounter_id(
    encounter_id: str,
    return_raw: bool = False,
    raise_exception: bool = True
) -> VRReportEntry or None:
    """Get Report Entry for given Encounter id.

    Args:
        encounter_id: Encounter id
        return_raw: should return as raw ReportEntry
        raise_exception: should raise exception

    Returns:
        ReportEntry
    """
    raw_vr_report_entries = get_vr_report_entry_dao_by_encounter_id(encounter_id)
    if not raw_vr_report_entries:
        message = (
            f"VR ReportEntry with encounter_id:{encounter_id} does not exist"
        )
        if raise_exception:
            reporting_v2_logger.exception(message)
            raise EntityNotFound(message)
        else:
            reporting_v2_logger.warning(message)
            return None

    if return_raw:
        return raw_vr_report_entries

    return generate_vr_report_entry(**raw_vr_report_entries)


def get_vr_report_entry_by_medical_record_id(
    medical_record_id: str,
    return_raw: bool = False,
    raise_exception: bool = True
) -> List[VRReportEntry] or None:
    """Get Report Entry for given MedicalRecord id.

    Args:
        medical_record_id: MedicalRecord id
        return_raw: should return as raw ReportEntry
        raise_exception: should raise exception

    Returns:
        ReportEntry
    """
    raw_vr_report_entries = list(get_vr_report_entry_dao_by_medical_record_id(medical_record_id))
    if not raw_vr_report_entries:
        message = (
            f"ReportEntry with medical_record_id:{medical_record_id} does not exist"
        )
        if raise_exception:
            reporting_v2_logger.exception(message)
            raise EntityNotFound(message)
        else:
            reporting_v2_logger.warning(message)
            return None

    if return_raw:
        return raw_vr_report_entries

    return [generate_vr_report_entry(**raw_vr_report_entry)
            for raw_vr_report_entry in raw_vr_report_entries]


def get_icd_report_entry_by_medical_record_id(
    medical_record_id: str,
    return_raw: bool = False,
    raise_exception: bool = True
) -> List[ICDReportEntry or dict] or None:
    """Get ICD Report Entry for given MedicalRecord id.

    Args:
        medical_record_id: MedicalRecord id
        return_raw: should return as raw ReportEntry
        raise_exception: should raise exception

    Returns:
        ReportEntry
    """
    raw_icd_report_entries = list(get_icd_report_entry_dao_by_medical_record_id(medical_record_id))

    if not raw_icd_report_entries:
        message = (
            f"ICD ReportEntry with encounter_id:{medical_record_id} does not exist"
        )
        if raise_exception:
            reporting_v2_logger.exception(message)
            raise EntityNotFound(message)
        else:
            reporting_v2_logger.warning(message)
            return None

    if return_raw:
        return raw_icd_report_entries

    return [generate_icd_report_entry(**raw_icd_report_entry)
            for raw_icd_report_entry in raw_icd_report_entries]


def get_icd_report_entry_by_encounter_id_and_icd_code(
    encounter_id: str,
    icd_code: str,
    return_raw: bool = False,
    raise_exception: bool = True
) -> ICDReportEntry or dict or None:
    """Get ICD Report Entry for given Encounter id and ICD code.

    Args:
        encounter_id: Encounter id
        icd_code: icd Code
        return_raw: should return as raw ReportEntry
        raise_exception: should raise exception

    Returns:
        ReportEntry
    """
    raw_report_entry = get_icd_report_entry_dao_by_encounter_id_and_icd_code(encounter_id, icd_code)
    if not raw_report_entry:
        message = (
            f"ReportEntry with encounter_id:{encounter_id} and icd_code:{icd_code} does not exist"
        )
        if raise_exception:
            reporting_v2_logger.exception(message)
            raise EntityNotFound(message)
        else:
            reporting_v2_logger.warning(message)
            return None

    if return_raw:
        return raw_report_entry

    return generate_icd_report_entry(**raw_report_entry)


def get_icd_report_entry_by_encounter_id(
    encounter_id: str,
    return_raw: bool = False,
    raise_exception: bool = True
) -> List[ICDReportEntry or dict] or None:
    """Get ICD Report Entry for given Encounter id.

    Args:
        encounter_id: Encounter id
        return_raw: should return as raw ReportEntry
        raise_exception: should raise exception

    Returns:
        ReportEntry
    """
    raw_icd_report_entries = list(get_icd_report_entry_dao_by_encounter_id(encounter_id))

    if not raw_icd_report_entries:
        message = (
            f"ICD ReportEntry with encounter_id:{encounter_id} does not exist"
        )
        if raise_exception:
            reporting_v2_logger.exception(message)
            raise EntityNotFound(message)
        else:
            reporting_v2_logger.warning(message)
            return None

    if return_raw:
        return raw_icd_report_entries

    return [generate_icd_report_entry(**raw_icd_report_entry)
            for raw_icd_report_entry in raw_icd_report_entries]


def get_vr_report_entry_by_id(
    report_entry_id: str,
    return_raw: bool = False
) -> VRReportEntry or dict:
    """Get MedicalRecordStatus DAO by MedicalRecordStatus id.

    Args:
        report_entry_id: ReportEntry id
        return_raw: should be returned as raw ReportEntry

    Returns:
        ReportEntry
    """
    report_entry_raw = get_vr_report_entry_dao_by_id(report_entry_id)
    if not report_entry_raw:
        raise EntityNotFound(f"ReportEntry id:{report_entry_id} does not exist")

    report_entry = generate_vr_report_entry(**report_entry_raw)
    if return_raw:
        return asdict(report_entry)

    return report_entry


def update_vr_report_entry_data(
    report_entry: VRReportEntry
) -> VRReportEntry:
    """Update Report Entry in Data base"""
    raw_report_entry = asdict(report_entry)

    report_entry_id = update_vr_report_entry_dao(
        raw_report_entry
    )

    if report_entry_id:
        updated_report_entry = get_vr_report_entry_dao_by_id(report_entry_id)
    else:
        raise EntityNotFound(f"VR ReportEntry id:{raw_report_entry['_id']} does not exist")

    return generate_vr_report_entry(**updated_report_entry)


def update_icd_report_entry_data(
    report_entry: ICDReportEntry,
) -> ICDReportEntry:
    """Update Report Entry in Data base"""
    raw_report_entry = asdict(report_entry)

    report_entry_id = update_icd_report_entry_dao(
        raw_report_entry
    )

    if report_entry_id:
        updated_report_entry = get_icd_report_entry_by_encounter_id_and_icd_code(
            raw_report_entry["encounter_id"],
            raw_report_entry["icd_code"],
            return_raw=True
        )
    else:
        raise EntityNotFound(f"ICD ReportEntry id:{raw_report_entry['_id']} does not exist")

    return generate_icd_report_entry(**updated_report_entry)


def update_report_status_for_encounter(
    encounter_id: str,
    status: str
) -> (str, List[str]):
    """Update Report status for all entries of the given Encounter id

    Args:
        encounter_id: Encounter id
        status: status

    Returns:
        vr_output_id, icd_output_ids
    """
    # update deleted status on VR report data
    vr_report_data_id = None
    try:
        vr_report_data = get_vr_report_entry_by_encounter_id(encounter_id)
        vr_report_data.status = status
        vr_report_data_id = vr_report_data._id
        updated_vr_report = update_vr_report_entry_data(vr_report_data)
    except EntityNotFound:
        reporting_v2_logger.warning(
            f"Status for VR Report entry with encounter_id:{encounter_id} "
            f"was not updated to {status}."
        )

    # update status on ICD report data
    icd_report_ids = []
    try:
        icd_report_data = get_icd_report_entry_by_encounter_id(encounter_id)
        for icd_report in icd_report_data:
            icd_report.status = status
            updated_icd_report = update_icd_report_entry_data(icd_report)
            icd_report_ids.append(icd_report._id)
    except EntityNotFound:
        reporting_v2_logger.warning(
            f"Status for ICD Report entry with encounter_id:{encounter_id} "
            f"was not updated to {status}."
        )

    return vr_report_data_id, icd_report_ids


def update_report_status_for_medical_record(
    medical_record_id: str,
    status: str
) -> (List[str], List[str]):
    """Update Report status for all entries of the given MedicalRecord id

    Args:
        medical_record_id: MedicalRecord id
        status: status

    Returns:
        vr_output_ids, icd_output_ids
    """
    # update deleted status on VR report data
    vr_report_data_id = []
    try:
        vr_report_data = get_vr_report_entry_by_medical_record_id(medical_record_id)
        for vr_report in vr_report_data:
            vr_report.status = status
            updated_vr_report = update_vr_report_entry_data(vr_report)
            vr_report_data_id.append(vr_report._id)
    except EntityNotFound:
        reporting_v2_logger.warning(
            f"Status for VR Report entry with medical_record_id:{medical_record_id} "
            f"was not updated to {status}."
        )

    # update status on ICD report data
    icd_report_ids = []
    try:
        icd_report_data = get_icd_report_entry_by_medical_record_id(medical_record_id)
        for icd_report in icd_report_data:
            icd_report.status = status
            updated_icd_report = update_icd_report_entry_data(icd_report)
            icd_report_ids.append(icd_report._id)
    except EntityNotFound:
        reporting_v2_logger.warning(
            f"Status for ICD Report entry with medical_record_id:{medical_record_id} "
            f"was not updated to {status}."
        )

    return vr_report_data_id, icd_report_ids


def delete_encounter_report_entry(
    encounter_id: str
) -> bool:
    """Delete reporting entry data for Encounter

    - Get all vr encounter reports
    - Get all icd encounter reports
    - update all report status to Delete all reports

    Args:
        encounter_id: Encounter id

    Returns:
        bool
    """
    deleted_count = delete_report_entries_daos_for_encounter_id(encounter_id)

    return True
