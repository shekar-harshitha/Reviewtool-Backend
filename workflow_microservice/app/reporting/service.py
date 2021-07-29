# -*- coding: utf-8 -*-
"""app.reporting.service.py

This module contains the business logic for reporting
"""
import sys
from dataclasses import dataclass, field, asdict
from functools import reduce
from typing import List

from app.icd_model_mapping.constants import plans
from app.service import service_wrapper
from logger import BaseLogger
import pandas
import s3fs
from marshmallow import ValidationError

from app.attestation.constants import REJECT_TYPE, AttestationTypes
from app.encounter.models import get_encounter_dao_by_id
from app.medical_record.models import get_medical_record_doa_by_id, get_medical_records_by_batch_id, \
    get_medical_records_without_output_reports, get_medical_records_by_status
from app.utils.general_utils.general_utils import string_to_date_parser, parse_int_for_sorting
from app.workflow.constants import COMPLETE, IN_PROGRESS
from app.workflow.models import workflow_id_from_workflow_collection
from config import Config
from app.batch.service import get_batch_by_id
from app.errors import EntityNotFound
from app.reporting.constants import OUTPUT_HEADER, REJECT_HEADER, MEDICAL_RECORD_ID, COMMERCIAL_OUTPUT_HEADER, \
    MEDICARE_OUTPUT_REPORT
from app.reporting.models import (
    get_vr_report_entry_dao_by_encounter_id, save_vr_report_entry_dao,
    get_icd_report_entry_dao_by_encounter_id_and_icd_code, get_vr_report_entry_dao_by_id,
    save_icd_report_entry_dao, update_vr_report_entry_dao, update_icd_report_entry_dao,
    get_icd_report_entry_dao_by_encounter_id, get_vr_report_entry_dao_by_medical_record_id,
    get_icd_report_entry_dao_by_medical_record_id, delete_report_entries_daos_for_encounter_id,
    get_vr_report_entry_dao_by_batch_id, delete_report_entries_daos_for_medical_record_id,
    upsert_reject_entry_dao, get_reject_report_entries_by_batch_id,
    get_icd_report_entry_dao_by_batch_id, get_reject_report, upsert_reject_report,
    delete_reject_report, get_encounter_ids_without_vr_reports,
    get_encounter_ids_without_icd_reports, get_unique_mr_count_on_vr_report_by_batch_id_dao
)

logger = BaseLogger('Reporting Service')



@dataclass
class OutputReport:
    """Output Report Combination of VR Report and ICD Report"""
    batch_id: str
    medical_record_id: str
    encounter_id: str
    status: str
    # output report meta data
    file_name: str
    # VR data
    vr_report_id: str
    page_count: str
    patient_name: str
    patient_name_page: str
    patient_name_matches: str
    patient_date_of_birth: str
    patient_date_of_birth_page: str
    patient_date_of_birth_matches: str
    patient_provider_name: str
    patient_provider_name_page: str
    patient_provider_credential: str
    patient_provider_credential_page: str
    patient_provider_credential_matches: str
    patient_provider_signature: str
    patient_provider_signature_page: str
    patient_provider_signature_present: str
    patient_dos: str
    patient_dos_page: str
    # ICD data
    icd_report_id: str
    hcc_found: bool
    icd_code: str
    icd_code_page: str
    plan: str
    hhs_cc: str or None
    hcc_v21: str or None
    hcc_v22: str or None
    hcc_v23: str or None
    hcc_v24: str or None
    hcc_v05: str or None


@dataclass
class RejectReport:
    """Reject Report"""
    _id: str
    batch_id: str
    medical_record_id: str
    file_name: str
    page_count: str
    reason: str
    validated: bool = field(default=False)
    submitted: bool = field(default=None)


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
    plan: str = field(default='')
    hhs_cc: str or None = field(default=None)
    hcc_v21: str or None = field(default=None)
    hcc_v22: str or None = field(default=None)
    hcc_v23: str or None = field(default=None)
    hcc_v24: str or None = field(default=None)
    hcc_v05: str or None = field(default=None)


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


def generate_output_report_entry(
    vr_report: VRReportEntry,
    icd_report: ICDReportEntry = None
) -> OutputReport:
    """Generate Report collection service model"""
    # No icd_report signals no ICD codes were found.
    if icd_report is None:
        # create empty icd report
        icd_report = generate_icd_report_entry(
            batch_id=vr_report.batch_id,
            medical_record_id=vr_report.medical_record_id,
            encounter_id=vr_report.encounter_id,
            file_name=vr_report.file_name,
            status=vr_report.status
        )

    # REMOVE _id
    vr_report = asdict(vr_report)
    vr_report["vr_report_id"] = vr_report["_id"]
    del vr_report["_id"]

    # fetch needed values from icd report
    icd_report_id = icd_report._id
    hcc_found = icd_report.hcc_found
    icd_code = icd_report.icd_code
    icd_code_page = icd_report.icd_code_page
    plan = icd_report.plan
    hhs_cc = icd_report.hhs_cc
    hcc_v21 = icd_report.hcc_v21
    hcc_v22 = icd_report.hcc_v22
    hcc_v23 = icd_report.hcc_v23
    hcc_v24 = icd_report.hcc_v24
    hcc_v05 = icd_report.hcc_v05

    return OutputReport(
        **vr_report,
        icd_report_id=icd_report_id,
        hcc_found=hcc_found,
        icd_code=icd_code,
        icd_code_page=icd_code_page,
        plan=plan,
        hhs_cc=hhs_cc,
        hcc_v21=hcc_v21,
        hcc_v22=hcc_v22,
        hcc_v23=hcc_v23,
        hcc_v24=hcc_v24,
        hcc_v05=hcc_v05
    )


def generate_reject_report(
    _id: str,
    batch_id: str,
    medical_record_id: str,
    **kwargs
) -> RejectReport:
    """Generate Reject Report"""
    return RejectReport(
        _id=_id,
        batch_id=batch_id,
        medical_record_id=medical_record_id,
        **kwargs
    )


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


@service_wrapper(logger=logger, msg='Create Encounter Patient Report Entry', details=['encounter_id'])
def create_encounter_patient_report_entry(
    encounter_id: str,
) -> dict:
    """create VR reporting entry data for Encounter

    Args:
        encounter_id: Encounter id

    Returns:
        ReportEntry
    """
    from app.medical_record.service import get_medical_record_by_id
    from app.encounter.service import get_encounter_by_id, get_vr_meta_data

    vr_page_keys = [
        "patient_name_page",
        "patient_date_of_birth_page",
        "patient_provider_name_page",
        "patient_provider_credential_page",
        "patient_provider_signature_page",
        "patient_dos_page",
    ]

    encounter = get_encounter_by_id(encounter_id)
    medical_record = get_medical_record_by_id(encounter.medical_record_id)
    batch_id = medical_record.batch_id

    report_row = get_vr_report_entry_by_encounter_id(
        encounter._id,
        raise_exception=False
    )
    vr_meta_data = get_vr_meta_data(encounter, medical_record)
    if report_row:
        # update page_ids to page numbers
        raw_report = asdict(report_row)
        for vr_key in vr_page_keys:
            if vr_key in vr_meta_data and vr_meta_data[vr_key]:
                # get page number and increase it by one since its 0 indexed
                vr_meta_data[vr_key] = int(vr_meta_data[vr_key]) + 1

        vr_report = {
            **raw_report,
            **vr_meta_data,
        }
        created_report_id = update_vr_report_entry_dao(vr_report)
        created_report = get_vr_report_entry_by_id(created_report_id)
    else:
        created_report = create_vr_report_entry(encounter_id, "In Progress", **vr_meta_data)

    return asdict(created_report)


@service_wrapper(logger=logger, msg='Save Encounter Patient Report Entry', details=['encounter_id', 'status'])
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
    from app.medical_record.service import get_medical_record_by_id
    from app.encounter.service import get_encounter_by_id

    encounter = get_encounter_by_id(encounter_id)
    medical_record = get_medical_record_by_id(encounter.medical_record_id)
    batch_id = medical_record.batch_id

    report_row = get_vr_report_entry_by_encounter_id(
        encounter._id,
        raise_exception=False
    )
    if report_row:
        # set KWARGS on report row and update.
        report_row_update = {
            **asdict(report_row),
            **kwargs
        }

        # update current entry
        updated_report = generate_vr_report_entry(
            **report_row_update,
        )
        created_report = update_vr_report_entry_data(updated_report)
    else:
        # create an entry
        updated_report = generate_vr_report_entry(
            file_name=medical_record.file_name,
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


@service_wrapper(logger=logger, msg='Create Encounter Report ICD Entry', details=['encounter_id'])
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
    from app.medical_record.service import get_medical_record_by_id
    from app.encounter.service import get_encounter_by_id, get_icd_meta_data

    encounter = get_encounter_by_id(encounter_id)
    medical_record = get_medical_record_by_id(encounter.medical_record_id)
    icd_codes = get_icd_meta_data(encounter, medical_record)
    created_reports = []
    for icd_code in icd_codes:
        updated_report = generate_icd_report_entry(
            encounter_id=encounter._id,
            status="Complete",
            **icd_code,
        )
        raw_report = asdict(updated_report)
        create_icd_report_entry(**raw_report)
        created_reports.append(
            create_icd_report_entry(**asdict(updated_report))
        )

    return created_reports


@service_wrapper(logger=logger, msg='Save Encounter Report ICD Entry', details=['encounter_id'])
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
    from app.medical_record.service import get_medical_record_by_id
    from app.encounter.service import get_encounter_by_id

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
        # set KWARGS on report row and update.
        report_row_update = {
            **report_row,
            **kwargs
        }
        # update current entry
        updated_report = generate_icd_report_entry(
            **report_row_update
        )
        created_report = update_icd_report_entry_data(updated_report)
    else:
        # create an entry
        updated_report = generate_vr_report_entry(
            file_name=medical_record.file_name,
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


@service_wrapper(logger=logger, msg='Create Reject Report', details=['medical_record_id', 'reason'])
def create_reject_report(
    medical_record_id: str,
    reason: str,
) -> RejectReport:
    """Create Reject Report for a Medical Record

    Args:
        medical_record_id:
        reason:

    Returns:

    """
    from app.medical_record.service import get_medical_record_by_id

    medical_record = get_medical_record_by_id(medical_record_id)
    batch_id = medical_record.batch_id
    page_count = medical_record.total_pages
    file_name = medical_record.file_name

    # Reason can not be None if Medical Record is not Rejected
    if not medical_record.reject and not reason:
        msg = f"Reason can not be None"
        logger.exception(msg)
        raise ValidationError(msg)

    reason = reason or medical_record.error['rationale']
    kwargs = {"reason": reason, "page_count": page_count, "file_name": file_name, "submitted": False}
    raw_reject_entry = upsert_reject_entry_dao(batch_id, medical_record_id, **kwargs)
    return asdict(generate_reject_report(**raw_reject_entry))


@service_wrapper(logger=logger, msg='Create VR Report Entry', details=['encounter_id', 'status'])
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

    vr_page_keys = [
        "patient_name_page",
        "patient_date_of_birth_page",
        "patient_provider_name_page",
        "patient_provider_credential_page",
        "patient_provider_signature_page",
        "patient_dos_page",
    ]

    # update page_ids to page numbers
    for vr_key in vr_page_keys:
        if vr_key in kwargs and kwargs[vr_key]:
            # get page number and increase it by one since its 0 indexed
            kwargs[vr_key] = int(kwargs[vr_key]) + 1

    raw_report_encounter_id = save_vr_report_entry_dao(
        encounter_id,
        status,
        **kwargs
    )

    report_entry = get_vr_report_entry_by_id(raw_report_encounter_id)

    return report_entry


@service_wrapper(logger=logger, msg='Create ICD Report Entry', details=['encounter_id', 'status'])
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


@service_wrapper(logger=logger, msg='Delete Reject Report Entry', details=['medical_record_id'])
def delete_reject_report_entry(
        medical_record_id: str,
) -> int:
    """
    Delete Reject Report Entries

    Args:
        medical_record_id: MedicalRecordId

    Returns:
        count
    """
    kwargs = {
        'medical_record_id': medical_record_id
    }
    count = delete_reject_report(**kwargs)
    return count


@service_wrapper(logger=logger, msg='Get Completed Medical Records', details=['batch_id', 'medical_record_id'])
def completed_medical_records(
        batch_id: str = None,
        medical_record_id: str = None,
) -> list:
    # get list of complete medical records for batch
    if batch_id:
        batch_id_param = batch_id
    else:
        batch_id_param = str(get_medical_record_doa_by_id(str(medical_record_id))['batch_id'])
    complete_medical_record_ids = [
        str(cmr['_id']) for cmr in
        get_medical_records_by_status(batch_id=batch_id_param).get(COMPLETE, [])
    ]
    return complete_medical_record_ids


@service_wrapper(logger=logger, msg='Create Batch Reports if Not Present', details=['batch_id', 'medical_record_id'])
def create_batch_reports_if_not_present(
        batch_id: str = None,
        medical_record_id: str = None,
):
    """Checking we have the necessary reports and creating them if not present

    Args:
        batch_id: batch_id to check and create reports for
        medical_record_id: medical_record_id to check and create reports for
    """
    if (batch_id is None and medical_record_id is None) or (batch_id is not None and medical_record_id is not None):
        raise Exception("One and only one of batch_id or medical_record_id arguments should be set when called")
    # Note: only creating reports for encounters with completed medical records
    complete_medical_records = completed_medical_records(batch_id=batch_id, medical_record_id=medical_record_id)
    query_call_args = {'batch_id': batch_id} if batch_id is not None else {'medical_record_id': medical_record_id}

    # VERIFY there is a VR report entry for each encounter and create one if not present
    encounters_without_vr_reports = get_encounter_ids_without_vr_reports(**query_call_args)
    logger.info(f'There are {len(encounters_without_vr_reports)} encounters without VR reports')
    for encounter_without_vr_report in encounters_without_vr_reports:
        encounter_medical_record_id = str(get_encounter_dao_by_id(encounter_without_vr_report)['medical_record_id'])
        if encounter_medical_record_id in complete_medical_records:
            logger.info(f'Creating VR report for encounter {encounter_without_vr_report}')
            create_encounter_patient_report_entry(encounter_id=encounter_without_vr_report)

    # VERIFY there is an ICD report entry for each encounter
    encounters_without_icd_reports = get_encounter_ids_without_icd_reports(**query_call_args)
    logger.info(f'There are {len(encounters_without_icd_reports)} encounters without ICD reports')
    for encounter_without_icd_report in encounters_without_icd_reports:
        encounter_medical_record_id = str(get_encounter_dao_by_id(encounter_without_icd_report)['medical_record_id'])
        if encounter_medical_record_id in complete_medical_records:
            logger.info(f'Creating ICD reports for encounter {encounter_without_icd_report}')
            create_encounter_report_icd_entry(encounter_id=encounter_without_icd_report)

    # VERIFY there are VR reports for medical records without any encounters
    if batch_id:
        medical_records = get_medical_records_without_output_reports(batch_id)
        for medical_record in medical_records:
            if str(medical_record['_id']) in complete_medical_records:
                save_vr_report_entry_dao(**{
                    'batch_id': medical_record['batch_id'],
                    'medical_record_id': medical_record['_id'],
                    'encounter_id': None,
                    'status': IN_PROGRESS,
                    'file_name': medical_record['file_name'],
                    'page_count': medical_record['total_pages']
                })
    elif medical_record_id:
        if medical_record_id in complete_medical_records and \
                len(list(get_vr_report_entry_dao_by_medical_record_id(medical_record_id))) == 0:
            medical_record = get_medical_record_doa_by_id(medical_record_id)
            save_vr_report_entry_dao(**{
                'batch_id': medical_record['batch_id'],
                'medical_record_id': medical_record['_id'],
                'encounter_id': None,
                'status': IN_PROGRESS,
                'file_name': medical_record['file_name'],
                'page_count': medical_record['total_pages']
            })

    # finished creating missing batch reports
    if batch_id:
        logger.info(f"Finished running create batch reports if not present for batch {batch_id}")
    else:
        logger.info(f"Finished running create batch reports if not present for medical record {medical_record_id}")


def get_unique_mr_count_on_vr_report_by_batch_id(batch_id: str) -> int:
    """
    Get unique Medical Record count on batch id.

    Args:
        batch_id: Batch Id

    Returns:
        Medical Record count on VR report
    """
    return get_unique_mr_count_on_vr_report_by_batch_id_dao(batch_id=batch_id)


@service_wrapper(logger=logger, msg='Get Output Report by Batch Id', details=['batch_id'])
def get_output_report_by_batch_id(batch_id: str) -> (List, int, str):
    """Get Output Report by Batch id

    Args:
        batch_id: Batch id

    Returns:
        List of reports
    """
    from app.batch.service import get_batch_by_id
    batch = get_batch_by_id(batch_id)
    # TODO: update get batch by id to return str id and not Object IDS

    # get unique mr count
    # note using VR report only since if their is no VR report the ICD report is ignored
    vr_mr_count = get_unique_mr_count_on_vr_report_by_batch_id(batch._id)

    # One vr report entry per encounter
    vr_report_entries_for_batch = get_vr_report_entry_by_batch_id(batch._id, raise_exception=False)

    # Many ICD report entry per encounter
    icd_report_entries_for_batch = get_icd_report_entry_by_batch_id(batch._id, raise_exception=False)

    # Create list of icd reports by encounter id map
    def reduce_icd_report_by_encounter_id(
        _icd_report_by_encounter_id: dict, _icd_report: ICDReportEntry
    ) -> dict:
        _encounter_id = _icd_report.encounter_id
        try:
            _icd_report_by_encounter_id[_encounter_id].append(_icd_report)
        except KeyError:
            _icd_report_by_encounter_id[_encounter_id] = [_icd_report]

        return _icd_report_by_encounter_id

    icd_report_by_encounter_id = reduce(
        reduce_icd_report_by_encounter_id,
        icd_report_entries_for_batch,
        {}
    )

    # Loop over VR reports and pull ICD reports from icd_report_by_encounter_id and create a
    # OutputReport from the two combined reports and push that into report_for_batch
    report_for_batch = []

    for vr_report in vr_report_entries_for_batch:
        encounter_id = vr_report.encounter_id

        try:
            icd_reports = icd_report_by_encounter_id[encounter_id]
        except KeyError:
            icd_reports = None

        if icd_reports:
            for icd_report in icd_reports:
                report_for_batch.append(
                    generate_output_report_entry(
                        vr_report,
                        icd_report
                    )
                )
        else:
            report_for_batch.append(
                generate_output_report_entry(
                    vr_report,
                    icd_reports
                )
            )

    # sort by file_name ASC, patient_dos_page ASC, patient_dos ASC, icd_code_page ASC
    report_for_batch_sorted = sorted(
        report_for_batch,
        key=lambda r: (
            r.file_name,
            parse_int_for_sorting(r.patient_dos_page),
            string_to_date_parser(r.patient_dos, '%Y%m%d'),
            parse_int_for_sorting(r.icd_code_page)
        )
    )
    return report_for_batch_sorted, vr_mr_count, batch.plan


@service_wrapper(logger=logger, msg='Can Submit Batch', details=['batch_id'])
def can_submit_batch(batch_id: str) -> (bool, bool):
    """
    Check if batch is in Complete status
    Check if batch has sent all rejects.

    Args:
        batch_id:

    Returns:
        is_complete, reject_is_sent
    """
    batch = get_batch_by_id(batch_id)
    # check if batch is in complete status
    complete_id = str(workflow_id_from_workflow_collection("Complete")["_id"])
    # TODO: Add check if all reject reports have been sent
    batch_status_is_complete = str(batch.state_id) == complete_id

    # check if batch reject report is sent
    reject_report = get_reject_report_entries_by_batch_id(batch_id)
    reject_report_sent = True

    for entry in reject_report:
        if not entry['submitted']:
            reject_report_sent = False
            break

    return batch_status_is_complete, reject_report_sent


@service_wrapper(logger=logger, msg='Get Reject Report by Batch Id', details=['batch_id'])
def get_reject_report_by_batch_id(batch_id: str) -> List:
    """Get Reject Report by Batch id

    Args:
        batch_id: Batch id

    Returns:
        List of reports
    """
    from app.batch.service import get_batch_by_id
    batch = get_batch_by_id(batch_id)

    # One Reject Report per Rejected Medical Record
    reject_entries_for_batch = get_reject_report_entries_by_batch_id(batch._id)
    reject_report = [generate_reject_report(**reject_entry) for reject_entry in reject_entries_for_batch]
    # sort by file_name ASC
    reject_report_sorted = sorted(reject_report, key=lambda rr: rr.file_name)
    return reject_report_sorted


@service_wrapper(logger=logger, msg='Get Reject Report by Medical Record Id', details=['medical_record_id'])
def get_reject_report_by_medical_record_id(medical_record_id: str) -> RejectReport:
    """Get Reject Report by Medical Record id

    Args:
        medical_record_id: Medical Record id

    Returns:
        List of reports
    """
    from app.medical_record.service import get_medical_record_by_id
    medical_record = get_medical_record_by_id(medical_record_id)
    kwargs = {
        MEDICAL_RECORD_ID: medical_record._id
    }
    reject_entries_for_medical_record = get_reject_report(**kwargs)

    return generate_reject_report(**reject_entries_for_medical_record[0])


@service_wrapper(
    logger=logger,
    msg='Update Reject Report',
    details=['reject_report._id', 'reject_report.batch_id', 'reject_report.medical_record_id']
)
def update_reject_report(reject_report: RejectReport) -> RejectReport:
    """
    Update Reject report.

    Args:
        reject_report: RejectReport with updated values

    Returns:
        RejectReport
    """
    raw_report = asdict(reject_report)
    updated_report = upsert_reject_report(**raw_report)
    return generate_reject_report(**updated_report)


@service_wrapper(logger=logger, msg='Get VR Report Entry By Batch Id', details=['batch_id'])
def get_vr_report_entry_by_batch_id(
    batch_id: str,
    return_raw: bool = False,
    raise_exception: bool = True
) -> List[VRReportEntry or dict]:
    """Get Report Entry for given Encounter id.

    Args:
        batch_id: Batch id
        return_raw: should return as raw ReportEntry
        raise_exception: should raise exception

    Returns:
        VRReportEntries
    """
    raw_vr_report_entries = get_vr_report_entry_dao_by_batch_id(batch_id)

    if not raw_vr_report_entries:
        message = (
            f"VR ReportEntry with batch_id:{batch_id} does not exist"
        )
        if raise_exception:
            logger.exception(message)
            raise EntityNotFound(message)
        else:
            logger.warning(message)
            return []

    if return_raw:
        return raw_vr_report_entries

    return [generate_vr_report_entry(**raw_vr_report) for raw_vr_report in raw_vr_report_entries]


@service_wrapper(logger=logger, msg='Get VR Report Entry By Encounter Id', details=['encounter_id'])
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
            logger.exception(message)
            raise EntityNotFound(message)
        else:
            logger.warning(message)
            return None

    if return_raw:
        return raw_vr_report_entries

    return generate_vr_report_entry(**raw_vr_report_entries)


@service_wrapper(logger=logger, msg='Get VR Report Entry By Medical Record Id', details=['medical_record_id'])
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
            logger.exception(message)
            raise EntityNotFound(message)
        else:
            logger.warning(message)
            return None

    if return_raw:
        return raw_vr_report_entries

    return [generate_vr_report_entry(**raw_vr_report_entry)
            for raw_vr_report_entry in raw_vr_report_entries]


@service_wrapper(logger=logger, msg='Get ICD Report Entry By Batch Id', details=['batch_id'])
def get_icd_report_entry_by_batch_id(
    batch_id: str,
    return_raw: bool = False,
    raise_exception: bool = True
) -> List[ICDReportEntry or dict]:
    """Get ICD Report Entry for given Batch id.

    Args:
        batch_id: Batch id
        return_raw: should return as raw ReportEntry
        raise_exception: should raise exception

    Returns:
        ReportEntry
    """
    raw_icd_report_entries = list(get_icd_report_entry_dao_by_batch_id(batch_id))

    if not raw_icd_report_entries:
        message = (
            f"ICD ReportEntry with batch_id:{batch_id} does not exist"
        )
        if raise_exception:
            logger.exception(message)
            raise EntityNotFound(message)
        else:
            logger.warning(message)
            return []

    if return_raw:
        return raw_icd_report_entries

    return [generate_icd_report_entry(**raw_icd_report_entry)
            for raw_icd_report_entry in raw_icd_report_entries]


@service_wrapper(logger=logger, msg='Get ICD Report Entry By Medical Record Id', details=['medical_record_id'])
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
            logger.exception(message)
            raise EntityNotFound(message)
        else:
            logger.warning(message)
            return None

    if return_raw:
        return raw_icd_report_entries

    return [generate_icd_report_entry(**raw_icd_report_entry)
            for raw_icd_report_entry in raw_icd_report_entries]


@service_wrapper(
    logger=logger,
    msg='Get ICD Report Entry By Encounter Id and ICD Code',
    details=['encounter_id', 'icd_code']
)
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
            logger.exception(message)
            raise EntityNotFound(message)
        else:
            logger.warning(message)
            return None

    if return_raw:
        return raw_report_entry

    return generate_icd_report_entry(**raw_report_entry)


@service_wrapper(logger=logger, msg='Get ICD Report Entry By Encounter Id', details=['encounter_id'])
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
            logger.exception(message)
            raise EntityNotFound(message)
        else:
            logger.warning(message)
            return None

    if return_raw:
        return raw_icd_report_entries

    return [generate_icd_report_entry(**raw_icd_report_entry)
            for raw_icd_report_entry in raw_icd_report_entries]


@service_wrapper(logger=logger, msg='Get VR Report Entry By Id', details=['report_entry_id'])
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


@service_wrapper(
    logger=logger,
    msg='Update VR Report Entry Data',
    details=['report_entry._id', 'report_entry.encounter_id']
)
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


@service_wrapper(
    logger=logger,
    msg='Update ICD Report Entry Data',
    details=['report_entry._id', 'report_entry.encounter_id']
)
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


@service_wrapper(logger=logger, msg='Update Report Status for Encounter', details=['encounter_id', 'status'])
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
        logger.warning(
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
        logger.warning(
            f"Status for ICD Report entry with encounter_id:{encounter_id} "
            f"was not updated to {status}."
        )

    return vr_report_data_id, icd_report_ids


@service_wrapper(logger=logger, msg='Update Report Status for Medical Record', details=['medical_record_id', 'status'])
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
        logger.warning(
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
        logger.warning(
            f"Status for ICD Report entry with medical_record_id:{medical_record_id} "
            f"was not updated to {status}."
        )

    return vr_report_data_id, icd_report_ids


@service_wrapper(logger=logger, msg='Delete Encounter Report Entry', details=['encounter_id'])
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


@service_wrapper(logger=logger, msg='Delete Medical Record Report Entries', details=['medical_record_id'])
def delete_medical_record_report_entries(
    medical_record_id: str
) -> int:
    """Delete reporting entry data for MedicalRecord

    Args:
        medical_record_id: Encounter id

    Returns:
        int
    """
    deleted_count = delete_report_entries_daos_for_medical_record_id(medical_record_id)

    return deleted_count


@service_wrapper(logger=logger, msg='Reject Medical Record', details=['medical_record_id', 'reason'])
def reject_medical_record(
    medical_record_id: str,
    reason: str
) -> RejectReport:
    """Reject a Medical record.Delete Output Report data for

    Delete vr and icd report data
    Add Reject Report meta data

    Args:
        medical_record_id: Medical Record id
        reason: reason for rejection

    Returns:
        Reject Report
    """
    deleted_count = delete_medical_record_report_entries(medical_record_id)
    reject_report_entry = create_reject_report(
        medical_record_id,
        reason
    )

    return reject_report_entry


@service_wrapper(logger=logger, msg='Upload Report for Batch Id', details=['batch_id', 'report_type'])
def upload_report_for_batch_id(batch_id: str, report_type: str) -> bool:
    """
    Upload Report to s3 bucket

    Args:
        batch_id: Batch Id
        report_type: string to fetch report type based off

    Returns:

    """
    batch = get_batch_by_id(batch_id)
    report_name = f'{batch.batch_name}-{report_type}'
    is_output = report_type == 'output'
    report_folder = 'Results' if is_output else 'Rejects'
    s3_folder = f's3://{Config.AWS_ENVIRONMENT_BUCKET}/{batch.customer}/{report_folder}/' \
                f'{report_name}.csv'

    if is_output:
        reports, _, plan = get_output_report_by_batch_id(batch._id)
        report_header = []
        if plan == plans.COMMERCIAL:
            report_header = COMMERCIAL_OUTPUT_HEADER
        elif plan == plans.MEDICARE:
            report_header = MEDICARE_OUTPUT_REPORT
    else:
        report_header = REJECT_HEADER
        reports = get_reject_report_by_batch_id(batch._id)

    # TODO: WATCH FOR OUT OF MEMORY ISSUE
    # We are loading full CSV data into memory
    csv_reports = create_csv_report(reports, report_header)
    # creating a DataFrame duplicate in memory
    df = pandas.DataFrame(csv_reports, columns=report_header)
    # creating a CSV File in memory
    bytes_to_write = df.to_csv().encode()

    # upload to s3
    file_was_uploaded = upload_report_file(s3_folder, bytes_to_write)

    if not file_was_uploaded:
        logger.exception(
            f'unable to upload {report_type} report for batch: {batch_id}')
        raise Exception(f'unable to upload {report_type} report for batch: {batch_id}')

    # update batch status if output report was generated
    if is_output:
        from app.batch_status.service import add_or_update_batch_status
        from app.workflow.models import workflow_id_from_workflow_collection

        submitted_id = str(workflow_id_from_workflow_collection("Submitted")["_id"])
        add_or_update_batch_status(submitted_id, batch_id)

    # update reject reports to submitted
    if not is_output:
        for report in reports:
            report.submitted = True
            update_reject_report(report)

    return True


@service_wrapper(logger=logger, msg='Create CSV Report')
def create_csv_report(
        reports_to_convert: List[OutputReport or RejectReport], headers: list) -> list:
    """
    Convert list of report entries to csv entries based on provided headers
    Args:
        reports_to_convert: reports
        headers: csv headers

    Returns:
        list
    """
    csv_data = []

    # loop over each report entry
    for report in reports_to_convert:
        if type(report) == OutputReport:
            plan = report.plan
        else:
            plan = None
        row_entry = []
        # loop over each header and pull data from current report
        for header in headers:
            # Output Report Starts here
            if header == "File Name":
                row_entry.append(report.file_name)
            elif header == "Page Count":
                row_entry.append(report.page_count)
            elif header == "Patient Name":
                row_entry.append(report.patient_name)
            elif header == "PtN Page":
                row_entry.append(report.patient_name_page)
            elif header == "Patient DOB":
                row_entry.append(report.patient_date_of_birth)
            elif header == "PD Page":
                row_entry.append(report.patient_date_of_birth_page)
            elif header == "Provider Name":
                row_entry.append(report.patient_provider_name)
            elif header == "PrN Page":
                row_entry.append(report.patient_provider_name_page)
            elif header == "Provider Credential":
                row_entry.append(report.patient_provider_credential)
            elif header == "Pr Cred Page":
                row_entry.append(report.patient_provider_credential_page)
            elif header == "Provider Signature":
                row_entry.append(report.patient_provider_signature)
            elif header == "PrSig Page":
                row_entry.append(report.patient_provider_signature_page)
            elif header == "Date of Service":
                row_entry.append(report.patient_dos)
            elif header == "DOS Page":
                row_entry.append(report.patient_dos_page)
            elif header == "HCC Found Y/N":
                row_entry.append(report.hcc_found)
            elif header == "ICD Dx Code":
                row_entry.append(report.icd_code)
            elif header == "ICD Page":
                row_entry.append(report.icd_code_page)
            elif plan == plans.COMMERCIAL and header == "HHS CC Category":
                row_entry.append(report.hhs_cc)
            elif plan == plans.MEDICARE and header == "HCC V21 Category":
                row_entry.append(report.hcc_v21)
            elif plan == plans.MEDICARE and header == "HCC V22 Category":
                row_entry.append(report.hcc_v22)
            elif plan == plans.MEDICARE and header == "HCC V23 Category":
                row_entry.append(report.hcc_v23)
            elif plan == plans.MEDICARE and header == "HCC V24 Category":
                row_entry.append(report.hcc_v24)
            elif plan == plans.MEDICARE and header == "HCC V05 Category":
                row_entry.append(report.hcc_v05)
            # Reject Report Starts here
            elif header == "Rationale":
                row_entry.append(report.reason)

        csv_data.append(row_entry)

    return csv_data


def upload_report_file(path: str, bytes_to_write: any):
    """
    Upload a file to an S3 bucket

    Args:
        path: s3 path
        bytes_to_write: file bytes to push


    Returns:
        True if file was uploaded, else False
    """
    # TODO: 24998 make this dynamic per environment
    try:
        fs = s3fs.S3FileSystem(key=Config.AWS_ACCESS_KEY, secret=Config.AWS_SECRET_KEY)
        with fs.open(path, 'wb') as f:
            f.write(bytes_to_write)
    except Exception as err:
        logger.exception(err)
        return False

    return True


@service_wrapper(logger=logger, msg='Validate Medical Record Report', details=['medical_record_id', 'user_id'])
def validate_medical_record_report(
        medical_record_id: str,
        user_id: str,
        attestation_data: dict = None,
) -> list:
    """
    Validate Medical Record on Reject Report.

    upsert Medical Record Status to Rejected.
    update Validated on report to True.

    Args:
        medical_record_id: MedicalRecord id
        user_id: User id
        attestation_data: data to create attestation for reject

    Returns:
        RejectReport
    """
    from app.workflow.models import workflow_id_from_workflow_collection
    from app.medical_record.service import get_medical_record_by_id
    from app.medical_record_status.service import update_medical_record_status_by_id
    from app.attestation.constants import SOFT_REJECT_TYPE
    from app.attestation.service import create_validate_reject_report_attestation, get_attestation_by_entity_id
    from app.authentication.models import get_user_v2
    from app.comments.service import save_comment
    from app.attestation.service import create_ocr_failure_attestation

    reject_id = str(workflow_id_from_workflow_collection("Rejected")["_id"])
    medical_record = get_medical_record_by_id(medical_record_id)

    # validate user_id
    user = get_user_v2(user_id)
    if user is None:
        raise EntityNotFound(f'User id:{user_id} does not exist.')

    if attestation_data is not None:
        # create reject attestation
        attestation_type = attestation_data.get('attestation_type')
        phase = attestation_data.get('phase')
        comment = attestation_data.get('comment')
        attestation_reason = attestation_data.get('reason')
        if attestation_type == AttestationTypes.OCR_FAILURE:
            create_ocr_failure_attestation(
                medical_record_id=medical_record_id,
                attestation_type=attestation_type,
                phase=phase,
                user_id=user_id
            )
    else:
        # get soft reject attestation reason
        attestation_reason = get_attestation_by_entity_id(
            entity_id=medical_record_id,
            attestation_type=SOFT_REJECT_TYPE,
            phase='foo'
        ).reason

    # update status to rejected if not already
    if str(medical_record.state_id) != reject_id:
        update_medical_record_status_by_id(
            reject_id,
            medical_record._id,
            reason=attestation_reason
        )

    # create validation attestation
    create_validate_reject_report_attestation(
        medical_record_id,
        user_id,
    )

    # add comment.
    save_comment(
        medical_record_id=medical_record._id,
        user_id=user_id,
        comment=attestation_reason,
        comment_type=REJECT_TYPE
    )

    # validate reject report
    report = get_reject_report_by_medical_record_id(medical_record_id)
    report.validated = True
    updated_report = update_reject_report(report)
    return [updated_report]
