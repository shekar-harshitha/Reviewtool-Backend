# -*- coding: utf-8 -*-
"""app.reporting.models.py

This module perform data CRUD base operations for the reporting collection.
"""
from dataclasses import dataclass, field, asdict
from bson import ObjectId
from pymongo import ReturnDocument
from logger import BaseLogger
from app.label_position.constants import ICD_SERVICE
from app.medical_record.constants import MEDICAL_RECORD_COLLECTION
from app.workflow.models import workflow_id_from_workflow_collection
from constants import ENCOUNTER_COLLECTION, LABEL_POSITION_COLLECTION
from manage import microservice_db as db
from app.errors import EntityNotFound
from app.models import MONGO_ID, DAOAbstract, models_wrapper
from app.reporting.constants import (
    ENCOUNTER_ID,
    REPORTING_VR_COLLECTION,
    REPORTING_ICD_COLLECTION,
    ICD_CODE,
    MEDICAL_RECORD_ID, BATCH_ID, REPORTING_REJECT_COLLECTION, IDS
)

logger = BaseLogger('Reporting Models')

@dataclass
class VRReportEntryDAO(DAOAbstract):
    """Report collection DAO model"""
    _id: ObjectId
    batch_id: ObjectId
    medical_record_id: ObjectId
    encounter_id: ObjectId
    status: str
    # output report meta data
    file_name: str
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


@dataclass
class ICDReportEntryDAO(DAOAbstract):
    """Report collection DAO model"""
    _id: ObjectId
    batch_id: ObjectId
    medical_record_id: ObjectId
    encounter_id: ObjectId
    status: str
    # output report meta data
    file_name: str
    hcc_found: bool = field(default=False)
    icd_code: str = field(default='')
    icd_code_page: str = field(default='')
    hhs_cc: str = field(default='')


@dataclass
class RejectReportDAO(DAOAbstract):
    """Reject Report"""
    _id: ObjectId
    batch_id: ObjectId
    medical_record_id: ObjectId
    file_name: str
    page_count: str
    reason: str
    validated: bool = field(default=False)
    submitted: bool = field(default=None)


def generate_vr_report_entry_dao(
    batch_id: str or ObjectId,
    medical_record_id: str or ObjectId,
    encounter_id: str or ObjectId,
    status: str,
    _id: str or ObjectId = None,
    **kwargs
) -> VRReportEntryDAO:
    """Generate Report collection service model"""
    return VRReportEntryDAO(
        _id=ObjectId(_id) if _id else -1,
        batch_id=ObjectId(batch_id),
        medical_record_id=ObjectId(medical_record_id),
        encounter_id=ObjectId(encounter_id),
        status=status,
        **kwargs
    )


def generate_icd_report_entry_dao(
    batch_id: str or ObjectId,
    medical_record_id: str or ObjectId,
    encounter_id: str or ObjectId,
    status: str,
    _id: str or ObjectId = None,
    **kwargs
) -> ICDReportEntryDAO:
    """Generate ICD Report"""
    return ICDReportEntryDAO(
        _id=ObjectId(_id) if _id else -1,
        batch_id=ObjectId(batch_id),
        medical_record_id=ObjectId(medical_record_id),
        encounter_id=ObjectId(encounter_id),
        status=status,
        **kwargs
    )


def generate_reject_report_dao(
    batch_id: str or ObjectId,
    medical_record_id: str or ObjectId,
    _id: str or ObjectId = None,
    **kwargs
) -> RejectReportDAO:
    """Generate Reject Report"""
    return RejectReportDAO(
        _id=ObjectId(_id) if _id else -1,
        batch_id=batch_id,
        medical_record_id=medical_record_id,
        **kwargs
    )


@models_wrapper(logger=logger, msg='Save VR Report Entry', details=['encounter_id', 'status'])
def save_vr_report_entry_dao(
    encounter_id: str,
    status: str,
    **kwargs
) -> str:
    """Create VR encounter report entry

    Args:
        encounter_id: Encounter Id
        status: status for entry
        **kwargs: ReportEntry meta data

    Returns:
        entry id
    """
    report_entry = generate_vr_report_entry_dao(
        encounter_id=encounter_id, status=status, **kwargs
    )
    raw_report_entry = db[REPORTING_VR_COLLECTION].insert_one(report_entry.as_dao_dic())
    return str(raw_report_entry.inserted_id)


@models_wrapper(logger=logger, msg='Save ICD Report Entry', details=['encounter_id', 'status', 'icd_code'])
def save_icd_report_entry_dao(
    encounter_id: str,
    status: str,
    icd_code: str,
    **kwargs
) -> dict:
    """Create ICD encounter report entry

    Args:
        encounter_id: Encounter Id
        status: status for entry
        icd_code: Icd Code
        **kwargs: ReportEntry meta data

    Returns:
        entry id
    """
    _filter = {ENCOUNTER_ID: ObjectId(encounter_id), ICD_CODE: icd_code}
    report_entry = generate_icd_report_entry_dao(
        encounter_id=encounter_id, icd_code=icd_code, status=status, **kwargs
    )
    raw_report_entry = db[
        REPORTING_ICD_COLLECTION
    ].find_one_and_update(
        _filter,
        {"$set": report_entry.as_dao_dic()},
        upsert=True,
        return_document=ReturnDocument.AFTER
    )
    return asdict(generate_icd_report_entry_dao(**raw_report_entry))


@models_wrapper(logger=logger, msg='Get VR Report Entry', details=['vr_entry_report_id'])
def get_vr_report_entry_dao_by_id(
    vr_entry_report_id: str,
) -> dict:
    """Get VR Report Entry by Id.

    Args:
        vr_entry_report_id: Encounter id

    Returns:
        Report Row
    """
    vr_entry_object_id = ObjectId(vr_entry_report_id)
    _filter = {MONGO_ID: vr_entry_object_id}
    raw_report_entry = db[
        REPORTING_VR_COLLECTION
    ].find_one(_filter)

    return raw_report_entry


@models_wrapper(logger=logger, msg='Get VR Report Entry by Medical Record Id', details=['medical_record_id'])
def get_vr_report_entry_dao_by_medical_record_id(
    medical_record_id: str,
) -> dict:
    """Get VR Report Entry by MedicalRecord Id.

    Args:
        medical_record_id: MedicalRecord id

    Returns:
        Report Row
    """
    medical_record_object_id = ObjectId(medical_record_id)
    _filter = {MEDICAL_RECORD_ID: medical_record_object_id}
    raw_report_entry = db[
        REPORTING_VR_COLLECTION
    ].find(_filter)

    return raw_report_entry


@models_wrapper(logger=logger, msg='Get ICD Report Entry by Batch Id', details=['batch_id'])
def get_icd_report_entry_dao_by_batch_id(
    batch_id: str,
) -> dict:
    """Get ICD Report Entry by Batch Id.

    Args:
        batch_id: Batch id

    Returns:
        Report Row
    """
    batch_object_id = ObjectId(batch_id)
    _filter = {BATCH_ID: batch_object_id}
    raw_report_entry = db[
        REPORTING_ICD_COLLECTION
    ].find(_filter)

    return raw_report_entry


@models_wrapper(logger=logger, msg='Get ICD Report Entry by Medical Record Id', details=['medical_record_id'])
def get_icd_report_entry_dao_by_medical_record_id(
    medical_record_id: str,
) -> dict:
    """Get ICD Report Entry by MedicalRecord Id.

    Args:
        medical_record_id: MedicalRecord id

    Returns:
        Report Row
    """
    medical_record_object_id = ObjectId(medical_record_id)
    _filter = {MEDICAL_RECORD_ID: medical_record_object_id}
    raw_report_entry = db[
        REPORTING_ICD_COLLECTION
    ].find(_filter)

    return raw_report_entry


@models_wrapper(logger=logger, msg='Get VR Report Entry by Batch Id', details=['batch_id'])
def get_vr_report_entry_dao_by_batch_id(
    batch_id: str,
) -> list:
    """Get VR Report Entries by Batch Id.

    Args:
        batch_id: Batch id

    Returns:

    """
    batch_object_id = ObjectId(batch_id)

    # get complete status id
    complete_workflow_id = workflow_id_from_workflow_collection('Complete')["_id"]

    # get complete medical record ids
    pipeline = [
        {'$match': {
            "batch_id": batch_object_id,
        }},
        {'$lookup': {
            'from': "patientRecordStatus",
            'localField': MONGO_ID,
            'foreignField': 'medical_record_id',
            'as': 'history'
        }},
        {'$replaceRoot': {
            'newRoot': {'$mergeObjects': [{'$arrayElemAt': ['$history', 0]}, '$$ROOT']}
        }},
        {'$unwind': '$state_history'},
        {'$sort': {"state_history.time_stamp": -1}},
        {'$group': {"_id": "$medical_record_id", 'state': {"$first": "$state_history.state"}}},
        {'$match': {'state': {'$eq': complete_workflow_id}}},
    ]

    complete_medical_record = db['patients'].aggregate(pipeline)
    complete_medical_record_ids = [record[MONGO_ID] for record in complete_medical_record]

    _filter = {
        BATCH_ID: batch_object_id,
        MEDICAL_RECORD_ID: {"$in": complete_medical_record_ids}
    }
    raw_report_entries = db[
        REPORTING_VR_COLLECTION
    ].find(_filter)

    return raw_report_entries


@models_wrapper(logger=logger, msg='Get VR Report Entry by Encounter Id', details=['encounter_id'])
def get_vr_report_entry_dao_by_encounter_id(
    encounter_id: str,
) -> dict:
    """Get VR Report Entry by Encounter Id.

    Args:
        encounter_id: Encounter id

    Returns:
        Report Row
    """
    encounter_object_id = ObjectId(encounter_id)
    _filter = {ENCOUNTER_ID: encounter_object_id}
    raw_report_entry = db[
        REPORTING_VR_COLLECTION
    ].find_one(_filter)

    return raw_report_entry


@models_wrapper(logger=logger, msg='Get VR Report Entry by Encounter Id and ICD Code', details=['encounter_id'])
def get_vr_report_entry_dao_by_encounter_id_and_icd_code(
    encounter_id: str,
) -> dict:
    """Get VR Report Entry by Encounter Id.

    Args:
        encounter_id: Encounter id

    Returns:
        Report Row
    """
    encounter_object_id = ObjectId(encounter_id)
    _filter = {ENCOUNTER_ID: encounter_object_id}
    raw_report_entry = db[
        REPORTING_VR_COLLECTION
    ].find_one(_filter)

    return raw_report_entry


@models_wrapper(logger=logger, msg='Get ICD Report Entry by Encounter Id', details=['encounter_id'])
def get_icd_report_entry_dao_by_encounter_id(
    encounter_id: str,
) -> dict:
    """Get ICD Report Entry by Encounter Id.

    Args:
        encounter_id: Encounter id

    Returns:
        Report Row
    """
    encounter_object_id = ObjectId(encounter_id)
    _filter = {ENCOUNTER_ID: encounter_object_id}
    raw_report_entry = db[
        REPORTING_ICD_COLLECTION
    ].find(_filter)

    return raw_report_entry


@models_wrapper(
    logger=logger,
    msg='Get ICD Report Entry by Encounter Id and ICD Code',
    details=['encounter_id', 'icd_code']
)
def get_icd_report_entry_dao_by_encounter_id_and_icd_code(
    encounter_id: str,
    icd_code: str,
) -> dict:
    """Get ICD Report Entry by Encounter Id.

    Args:
        encounter_id: Encounter id
        icd_code: ICD code

    Returns:
        Report Row
    """
    encounter_object_id = ObjectId(encounter_id)
    _filter = {ENCOUNTER_ID: encounter_object_id, ICD_CODE: icd_code}
    raw_report_entry = db[
        REPORTING_ICD_COLLECTION
    ].find_one(_filter)

    return raw_report_entry


@models_wrapper(logger=logger, msg='Update VR Report Entry')
def update_vr_report_entry_dao(
    raw_entry: dict
) -> str or None:
    """Update VR ReportEntry by Id

    Args:
        raw_entry

    Returns:
        ReportEntry id
    """
    report_entry = generate_vr_report_entry_dao(**raw_entry)
    db_filter = {MONGO_ID: report_entry._id}
    raw_encounters = db[
        REPORTING_VR_COLLECTION
    ].update_one(
        db_filter,
        {
            "$set": report_entry.as_dao_dic()
        },

    )
    if raw_encounters.matched_count > 0:
        return str(raw_entry["_id"])

    return None


@models_wrapper(logger=logger, msg='Update ICD Report Entry')
def update_icd_report_entry_dao(
    raw_entry: dict
) -> str or None:
    """Update icd ReportEntry by Id

    Args:
        raw_entry

    Returns:
        ReportEntry id
    """
    # set Object ids
    report_entry = generate_icd_report_entry_dao(**raw_entry)
    db_filter = {MONGO_ID: report_entry._id}
    raw_encounters = db[
        REPORTING_ICD_COLLECTION
    ].update_one(
        db_filter,
        {
            "$set": report_entry.as_dao_dic()
        }
    )
    if raw_encounters.matched_count > 0:
        return str(raw_entry["_id"])

    return None


@models_wrapper(logger=logger, msg='Delete VR Report Entry by Encounter Id', details=['encounter_id'])
def delete_vr_report_entry_for_encounter_id(encounter_id: str) -> int:
    """Delete Documents for encounter id on both VR collection"""
    # set Object ids
    db_filter = {ENCOUNTER_ID: ObjectId(encounter_id)}
    deleted = db[REPORTING_VR_COLLECTION].delete_many(db_filter)
    return deleted.deleted_count


@models_wrapper(logger=logger, msg='Delete ICD Report Entry by Encounter Id', details=['encounter_id'])
def delete_icd_report_entry_for_encounter_id(encounter_id: str) -> int:
    """Delete Documents for encounter id on bothICD collection"""
    # set Object ids
    db_filter = {ENCOUNTER_ID: ObjectId(encounter_id)}
    deleted = db[REPORTING_ICD_COLLECTION].delete_many(db_filter)
    return deleted.deleted_count


@models_wrapper(logger=logger, msg='Delete Report Entries by Encounter Id', details=['encounter_id'])
def delete_report_entries_daos_for_encounter_id(
    encounter_id: str
) -> int:
    """Delete Documents for encounter id on both VR and ICD collection"""
    vr_reports_deleted = delete_vr_report_entry_for_encounter_id(encounter_id)
    icd_reports_deleted = delete_icd_report_entry_for_encounter_id(encounter_id)
    return vr_reports_deleted + icd_reports_deleted


@models_wrapper(logger=logger, msg='Delete VR Report Entry by Medical Record Id', details=['medical_record_id'])
def delete_vr_report_entry_for_medical_record_id(medical_record_id: str) -> int:
    """Delete Documents for MedicalRecord id on both VR collection"""
    # set Object ids
    db_filter = {MEDICAL_RECORD_ID: ObjectId(medical_record_id)}
    deleted = db[REPORTING_VR_COLLECTION].delete_many(db_filter)
    return deleted.deleted_count


@models_wrapper(logger=logger, msg='Delete ICD Report Entry by Medical Record Id', details=['medical_record_id'])
def delete_icd_report_entry_for_medical_record_id(medical_record_id: str) -> int:
    """Delete Documents for MedicalRecord id on both VR collection"""
    # set Object ids
    db_filter = {MEDICAL_RECORD_ID: ObjectId(medical_record_id)}
    deleted = db[REPORTING_VR_COLLECTION].delete_many(db_filter)
    return deleted.deleted_count


@models_wrapper(logger=logger, msg='Delete Report Entries by Medical Record Id', details=['medical_record_id'])
def delete_report_entries_daos_for_medical_record_id(
    medical_record_id: str
) -> int:
    """Delete Documents for MedicalRecord on both VR and ICD collection"""
    vr_reports_deleted = delete_vr_report_entry_for_medical_record_id(medical_record_id)
    icd_reports_deleted = delete_icd_report_entry_for_medical_record_id(medical_record_id)
    return vr_reports_deleted + icd_reports_deleted


@models_wrapper(logger=logger, msg='Upsert Reject Entries', details=['batch_id', 'medical_record_id'])
def upsert_reject_entry_dao(
    batch_id: str,
    medical_record_id: str,
    **kwargs
) -> dict:
    """upsert Reject Report for Rejected Medical Record"""
    reject_report = generate_reject_report_dao(
        batch_id=batch_id,
        medical_record_id=medical_record_id,
        **kwargs
    )
    raw_report_entry = db[
        REPORTING_REJECT_COLLECTION
    ].find_one_and_update(
        {
            BATCH_ID: ObjectId(batch_id),
            MEDICAL_RECORD_ID: ObjectId(medical_record_id)
        },
        {"$set": reject_report.as_dao_dic()},
        upsert=True,
        return_document=ReturnDocument.AFTER
    )
    return asdict(generate_reject_report_dao(**raw_report_entry))


@models_wrapper(logger=logger, msg='Get Reject Report Entries by Batch Id', details=['batch_id'])
def get_reject_report_entries_by_batch_id(
    batch_id: str
) -> list:
    """Get Reject Report Entry by Batch Id.

        Args:
            batch_id: Batch id

        Returns:
            list of Reject Report Entries
    """
    batch_object_id = ObjectId(batch_id)
    _filter = {BATCH_ID: batch_object_id}
    raw_report_entry = db[
        REPORTING_REJECT_COLLECTION
    ].find(_filter)

    return raw_report_entry


@models_wrapper(logger=logger, msg='Get Reject Report')
def get_reject_report(
        **kwargs
) -> list:
    """
    get a RejectReport document from the 'reportingReject' Collection.

    Args:
        **kwargs: args to filter collection by.

    Returns:
        RejectReport

    Raises:
        EntityNotFound if nothing is found
    """
    _filter = {**kwargs}

    for _id in IDS:
        if _id in _filter:
            _filter[_id] = ObjectId(_filter[_id])

    raw_report_entry = list(db[
        REPORTING_REJECT_COLLECTION
    ].find(_filter))

    if raw_report_entry:
        return raw_report_entry

    raise EntityNotFound(f"RejectReport with values {_filter} do not exist.")


@models_wrapper(logger=logger, msg='Upsert Reject Report')
def upsert_reject_report(
        **kwargs
) -> dict:
    """
    get a RejectReport document from the 'reportingReject' Collection.

    Args:
        **kwargs: args to filter collection by.

    Returns:
        RejectReport

    Raises:
        EntityNotFound if nothing is found
    """
    _filter = {}
    upsert_values = {**kwargs}

    for _id in IDS:
        if _id in upsert_values:
            uuid = ObjectId(upsert_values[_id])
            _filter[_id] = uuid
            upsert_values[_id] = uuid

    raw_report_entry = db[
        REPORTING_REJECT_COLLECTION
    ].find_one_and_update(
        _filter, {'$set': {**upsert_values}}, upsert=True, return_document=ReturnDocument.AFTER)

    if raw_report_entry:
        return raw_report_entry

    raise EntityNotFound(f"RejectReport with values {_filter} do not exist.")


@models_wrapper(logger=logger, msg='Delete Reject Report')
def delete_reject_report(
        **kwargs
) -> bool:
    """
    Delete RejectReport document from the 'reportingReject' Collection.

    Args:
        **kwargs: args to filter collection by.

    Returns:
        true if removed

    Raises:
        EntityNotFound if nothing is found
    """
    _filter = {}
    upsert_values = {**kwargs}

    for _id in IDS:
        if _id in upsert_values:
            uuid = ObjectId(upsert_values[_id])
            _filter[_id] = uuid
            upsert_values[_id] = uuid

    raw_report_entry = db[
        REPORTING_REJECT_COLLECTION
    ].find_one_and_delete(_filter)

    if raw_report_entry:
        return raw_report_entry

    raise EntityNotFound(f"RejectReport with values {_filter} do not exist.")


@models_wrapper(logger=logger, msg='Get Encounters without VR Reports', details=['batch_id', 'medical_record_id'])
def get_encounter_ids_without_vr_reports(
        batch_id: str = None,
        medical_record_id: str = None,
) -> set:
    """Returns the list of encounter ids for encounter with no report for batch

    Args:
        batch_id: the batch id string
        medical_record_id: the medical record id string

    Returns:
        list of encounter_ids
    """
    if (batch_id is None and medical_record_id is None) or (batch_id is not None and medical_record_id is not None):
        raise Exception("One and only one of batch_id or medical_record_id arguments should be set when called")
    # get deleted status id
    deleted_workflow_id = workflow_id_from_workflow_collection('Deleted')["_id"]
    # create pipeline
    pipeline = []
    # get medical record ids
    if batch_id is not None:
        batch_id = ObjectId(batch_id)
        pipeline.extend([
            # starting with batch ID
            {'$match': {'batch_id': batch_id}},
        ])
    else:
        medical_record_id = ObjectId(medical_record_id)
        pipeline.extend([
            # starting with medical record ID
            {'$match': {MONGO_ID: medical_record_id}},
        ])
    pipeline.extend([
        # mapping to valid encounters from each medical record
        {'$lookup': {
            'from': ENCOUNTER_COLLECTION,
            'localField': '_id',
            'foreignField': 'medical_record_id',
            'as': 'encounter_doc'
        }},
        {'$unwind': '$encounter_doc'},
        {'$match': {'encounter_doc.is_valid': {'$ne': 'no'}}},
        # only keeping encounters which don't have a VR report
        {'$lookup': {
            'from': REPORTING_VR_COLLECTION,
            'localField': 'encounter_doc._id',
            'foreignField': 'encounter_id',
            'as': 'reporting_doc'
        }},
        {'$unwind': {
            'path': '$reporting_doc',
            'preserveNullAndEmptyArrays': True
        }},
        {'$match': {'reporting_doc': None}},
        # projecting to encounters
        {'$project': {
            'encounter_id': '$encounter_doc._id'
        }},
        # only keeping encounters which have not been deleted
        {'$lookup': {
            'from': 'encounterStatus',
            'localField': 'encounter_id',
            'foreignField': 'encounter_id',
            'as': 'status_doc'
        }},
        {'$replaceRoot': {
            'newRoot': {'$mergeObjects': [{'$arrayElemAt': ['$status_doc', 0]}, '$$ROOT']}
        }},
        {'$unwind': '$state_history'},
        {'$sort': {"state_history.time_stamp": -1}},
        {'$group': {"_id": "$encounter_id", 'state': {"$first": "$state_history.state"}}},
        {'$match': {'state': {'$ne': deleted_workflow_id}}},
    ])
    encounters_without_vr_reports = db[MEDICAL_RECORD_COLLECTION].aggregate(pipeline)

    return set([str(ewvr['_id']) for ewvr in encounters_without_vr_reports])


@models_wrapper(logger=logger, msg='Get Encounters without ICD Reports', details=['batch_id', 'medical_record_id'])
def get_encounter_ids_without_icd_reports(
        batch_id: str = None,
        medical_record_id: str = None,
) -> list:
    """Returns the list of encounter ids for encounter with no report for batch

    Args:
        batch_id: the batch id string
        medical_record_id: the medical record id string

    Returns:
        list of encounter_ids
    """
    if (batch_id is None and medical_record_id is None) or (batch_id is not None and medical_record_id is not None):
        raise Exception("One and only one of batch_id or medical_record_id arguments should be set when called")

    # get deleted status id
    deleted_workflow_id = workflow_id_from_workflow_collection('Deleted')["_id"]

    if batch_id is not None:
        batch_id = ObjectId(batch_id)
        medical_record_ids = [
            i[MONGO_ID] for i in
            db[MEDICAL_RECORD_COLLECTION].find({'batch_id': batch_id}, {MONGO_ID: 1})
        ]
    else:
        medical_record_id = ObjectId(medical_record_id)
        medical_record_ids = [medical_record_id]
    # defining the pipeline
    pipeline = [
        {'$match': {
            'medical_record_id': {'$in': medical_record_ids},
            'service': ICD_SERVICE,
            'is_valid': {'$ne': 'no'},
            'deleted': False,
        }},
        # mapping to valid encounters from each medical record
        {'$lookup': {
            'from': ENCOUNTER_COLLECTION,
            'localField': 'encounter_id',
            'foreignField': MONGO_ID,
            'as': 'encounter_doc'
        }},
        {'$match': {
            '$and': [
                {'encounter_doc.0.is_valid':{"$exists": True}},
                {'encounter_doc.0.is_valid': {'$ne': 'no'}}
            ]
        }},
        # getting counts and comparing
        {'$group': {
            '_id': '$encounter_id',
            'label_position_count': {'$sum': 1}
        }},
        {'$lookup': {
            'from': REPORTING_ICD_COLLECTION,
            'localField': '_id',
            'foreignField': 'encounter_id',
            'as': 'reporting_doc'
        }},
        {'$project': {
            '_id': 1,
            'label_position_count': 1,
            'reporting_count': {'$size': '$reporting_doc'}
        }}
    ]
    missing_encounters = []
    result_generator = db[LABEL_POSITION_COLLECTION].aggregate(pipeline)
    for item in result_generator:
        if item['label_position_count'] != item['reporting_count']:
            missing_encounters.append(item['_id'])

    # check status is not deleted pipeline
    pipeline_2 = [
        {'$match': {
            'encounter_id': {'$in': missing_encounters}
        }},
        {'$unwind': '$state_history'},
        {'$sort': {"state_history.time_stamp": -1}},
        {'$group': {"_id": "$encounter_id", 'state': {"$first": "$state_history.state"}}},
        {'$match': {'state': {'$ne': deleted_workflow_id}}},
    ]
    encounters_without_icd_reports = db['encounterStatus'].aggregate(pipeline_2)

    return [str(ewicdr['_id']) for ewicdr in encounters_without_icd_reports]


@models_wrapper(logger=logger, msg='Get Unique MR Count on VR Report by Batch', details=['batch_id'])
def get_unique_mr_count_on_vr_report_by_batch_id_dao(batch_id: str) -> int:
    """
    Get unique Medical Record count on batch id.

    Args:
        batch_id: Batch Id

    Returns:
        Medical Record count on report
    """
    # get complete status id
    complete_workflow_id = workflow_id_from_workflow_collection('Complete')["_id"]

    batch_object_id = ObjectId(batch_id)
    _filter = {BATCH_ID: batch_object_id}
    raw_report_entries = db[
        REPORTING_VR_COLLECTION
    ].distinct("medical_record_id", _filter)

    # check medical record status is complete
    pipeline_2 = [
        {'$match': {
            'medical_record_id': {'$in': raw_report_entries}
        }},
        {'$unwind': '$state_history'},
        {'$sort': {"state_history.time_stamp": -1}},
        {'$group': {"_id": "$medical_record_id", 'state': {"$first": "$state_history.state"}}},
        {'$match': {'state': {'$eq': complete_workflow_id}}},
    ]
    complete_medical_record_ids = db['patientRecordStatus'].aggregate(pipeline_2)

    return len(list(complete_medical_record_ids))
