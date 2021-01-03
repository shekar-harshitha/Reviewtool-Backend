# -*- coding: utf-8 -*-
"""v2.reporting.models.py

This module perform data CRUD base operations for the reporting collection.
"""
from dataclasses import dataclass, field
from bson import ObjectId

from manage import microservice_db as db
from v2.models import MONGO_ID, DAOAbstract
from v2.reporting import reporting_v2_logger
from v2.reporting.constants import ENCOUNTER_ID, ICD_CODE, REPORTING_COLLECTION


@dataclass
class ReportEntryDAO(DAOAbstract):
    """Report collection DAO model"""
    _id: ObjectId
    batch_id: ObjectId
    medical_record_id: ObjectId
    encounter_id: ObjectId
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


def generate_report_entry_dao(
    batch_id: str or ObjectId,
    medical_record_id: str or ObjectId,
    encounter_id: str or ObjectId,
    status: str,
    _id: str or ObjectId = None,
    **kwargs
) -> ReportEntryDAO:
    """Generate Report collection service model"""
    return ReportEntryDAO(
        _id=ObjectId(_id) if _id else -1,
        batch_id=ObjectId(batch_id),
        medical_record_id=ObjectId(medical_record_id),
        encounter_id=ObjectId(encounter_id),
        status=status,
        **kwargs
    )


def save_encounter_report_entry_dao(
    encounter_id: str,
    icd_code: str,
    status: str,
    **kwargs
) -> str:
    """Create encounter report entry

    Args:
        encounter_id: Encounter Id
        icd_code: Icd Code
        status: status for entry
        **kwargs: ReportEntry meta data

    Returns:
        entry id
    """
    try:
        report_entry = generate_report_entry_dao(
            encounter_id=encounter_id, icd_code=icd_code, status=status, **kwargs
        )
        raw_report_entry = db[REPORTING_COLLECTION].insert_one(report_entry.as_dao_dic())
        return str(raw_report_entry.inserted_id)
    except Exception as error:
        reporting_v2_logger.exception(error)
        raise Exception(error)


def get_report_entry_daos_by_encounter_id(
    encounter_id: str,
) -> dict:
    """Get Report Entry by Encounter Id.

    Args:
        encounter_id: Encounter id

    Returns:
        Report Row
    """
    try:
        encounter_object_id = ObjectId(encounter_id)
        _filter = {ENCOUNTER_ID: encounter_object_id}
        raw_report_entry = db[
            REPORTING_COLLECTION
        ].find(_filter)

        return raw_report_entry
    except Exception as error:
        reporting_v2_logger.exception(error)
        raise Exception(error)


def get_report_entry_daos_by_encounter_id_and_icd_code(
    encounter_id: str,
    icd_code: str,
) -> dict:
    """Get Report Entry by Encounter Id.

    Args:
        encounter_id: Encounter id

    Returns:
        Report Row
    """
    try:
        encounter_object_id = ObjectId(encounter_id)
        _filter = {ENCOUNTER_ID: encounter_object_id, ICD_CODE: icd_code}
        raw_report_entry = db[
            REPORTING_COLLECTION
        ].find_one(_filter)

        return raw_report_entry
    except Exception as error:
        reporting_v2_logger.exception(error)
        raise Exception(error)


def get_report_entry_doa_by_id(
    _id: str
) -> dict:
    """Get ReportEntry by ReportEntry id

    Args:
        _id: ReportEntry Id

    Returns:
        ReportEntry
    """
    try:
        report_entry_id = ObjectId(_id)
        _filter = {MONGO_ID: report_entry_id}
        raw_report_entry = db[
            REPORTING_COLLECTION
        ].find_one(_filter)

        return raw_report_entry
    except Exception as error:
        reporting_v2_logger.exception(error)
        raise Exception(error)


def update_report_entry_dao(
    raw_entry: dict
) -> str or None:
    """Update ReportEntry by Id

    Args:
        raw_entry

    Returns:
        ReportEntry id
    """
    try:
        # set Object ids
        report_entry = generate_report_entry_dao(**raw_entry)
        db_filter = {MONGO_ID: report_entry._id}
        raw_encounters = db[
            REPORTING_COLLECTION
        ].update_one(
            db_filter,
            {
                "$set": report_entry.as_dao_dic()
            }
        )
        if raw_encounters.matched_count > 0:
            return str(raw_entry["_id"])

        return None
    except Exception as error:
        reporting_v2_logger.exception(error)
        raise Exception(error)
