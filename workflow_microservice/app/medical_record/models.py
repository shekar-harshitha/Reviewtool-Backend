# -*- coding: utf-8 -*-
"""app.medical_record.models.py

This module perform data CRUD base operations for the medical_record collection.

TODO: 23209 clean up exception handling
"""
from collections import Generator
from dataclasses import field, dataclass, asdict
from datetime import datetime

import pymongo
from bson.objectid import ObjectId
from bson.errors import InvalidId
from marshmallow import ValidationError

import constants as constant
from manage import microservice_db as db
from app.medical_record import medical_record_v2_logger
from app.medical_record.constants import (
    MEDICAL_RECORD_COLLECTION,
    RECORD_CONTENT_PAGE_ID_KEY,
    RECORD_CONTENT_PAGE,
    RECORD_CONTENT,
    BATCH_ID,
)
from app.models import MONGO_ID, DAOAbstract


@dataclass
class MedicalRecord(DAOAbstract):
    """MedicalRecord Object"""
    file_name: str
    s3_url: str
    batch_id: ObjectId or str
    medical_record_name: str = field(default=None)
    _id: ObjectId or str = field(default=-1)
    total_pages: int = field(default=0)
    record_content: list = field(default_factory=list)
    comment: str = field(default='')
    priority: str = field(default='low')
    reject: bool = field(default=False)
    error: dict = field(default_factory=dict)
    confidence_score: float = field(default=0)
    state_id: ObjectId or str = field(default=None)
    assigned_id: ObjectId or str = field(default=None)
    date_assigned: datetime = field(default=None)
    time_stamp: datetime = field(default=datetime.utcnow())


def generate_medical_record_dao(
    file_name: str,
    s3_url: str,
    batch_id: str,
    medical_record_name: str,
    total_pages: int,
    record_content: list = None,
    _id: str = -1,
    comment: str = '',
    priority: str = 'low',
    reject: bool = False,
    error: dict = None,
    confidence_score: float = 0,
    state_id: str = None,
    assigned_id: str = None,
    date_assigned: datetime = None,
    time_stamp: datetime = datetime.utcnow(),
    **kwargs
) -> MedicalRecord:
    """Generate a Medical Record

    Args:
        _id: data base id for a MedicalRecord
        file_name: name of medical record file
        medical_record_name: Human readable name
        s3_url: link to s3 url
        batch_id: database id for parent batch
        total_pages: total pages on the MedicalRecord
        record_content: list of id's for ocr pages
        comment: comment on MedicalRecord
        priority: priority enum
        confidence_score: service level confidence.
        reject: is Medical Record Rejected,
        error: dict containing reason for reject,
        state_id: the state id
        assigned_id: the assignee id
        date_assigned: timestamp of when mr was assigned to current assignee
        time_stamp: UTC datetime of medical record

    Returns:
        MedicalRecord
    """
    if not record_content:
        record_content = []

    if state_id:
        state_id = ObjectId(state_id)

    if assigned_id:
        assigned_id = ObjectId(assigned_id)

    return MedicalRecord(
        _id=_id,
        medical_record_name=medical_record_name,
        file_name=file_name,
        s3_url=s3_url,
        batch_id=ObjectId(batch_id),
        total_pages=total_pages,
        record_content=[ObjectId(ocr_page_id) for ocr_page_id in record_content],
        comment=comment,
        priority=priority.lower(),
        reject=reject,
        error=error,
        confidence_score=confidence_score,
        state_id=state_id,
        assigned_id=assigned_id,
        date_assigned=date_assigned,
        time_stamp=time_stamp
    )


def add_medical_record(
    file_name: str,
    s3_url: str,
    batch_id: str,
    medical_record_name: str,
    total_pages: int,
    time_stamp: datetime = datetime.utcnow()
) -> str:
    """Add MedicalRecord to the Patient collection

    Args:
        file_name: name of medical record file
        s3_url: s3 url for PDF file
        batch_id: Batch Data base Id
        medical_record_name: Human readable MedicalRecord identifier
        total_pages: total pages on the MedicalRecord
        time_stamp: UTC datetime of medical record

    Returns:
        MedicalRecord id
    """
    try:
        medical_record_dao = generate_medical_record_dao(
            file_name=file_name,
            s3_url=s3_url,
            batch_id=batch_id,
            medical_record_name=medical_record_name,
            total_pages=total_pages,
            time_stamp=time_stamp
        )
        raw_medical_record = medical_record_dao.as_dao_dic()
        medical_record_entry = db[MEDICAL_RECORD_COLLECTION].insert_one(raw_medical_record)
        return str(medical_record_entry.inserted_id)
    except Exception as error:
        medical_record_v2_logger.exception(error)
        raise Exception(error)


def get_medical_record_doa_by_id(_id: str):
    """Get MedicalRecord from the Patients collection by id.

    Args:
        _id: MedicalRecord id

    Returns:
        MedicalRecord as dict
    """
    try:
        medical_record_object_id = ObjectId(_id)
        _filter = {MONGO_ID: medical_record_object_id}
        medical_record__raw = db[
            MEDICAL_RECORD_COLLECTION
        ].find_one(_filter)
        return asdict(generate_medical_record_dao(**medical_record__raw))
    except Exception as error:
        medical_record_v2_logger.exception(error)


def get_medical_record_assigned_to_user_daos(
        user_id: str,
        status: list = None,
        pagination: dict = None,
        query: dict = None,
) -> (Generator, dict):
    """
    Get MedicalRecords assigned to a given User.

    Args:
        user_id: User id
        status: Workflow Status id to filter by
        query: Filter on medical record name
        pagination: Dict of pagination values if none will run on entire collection.

    Returns:
        List of rawMedicalRecordDAO, pagination dict
    """
    # initial required filter medical_record_id
    db_filter = {"assigned_id": ObjectId(user_id)}
    if status:
        db_filter["state_id"] = {
            "$in": [ObjectId(_id) for _id in status]
        }

    # setup contains search
    if query:
        collection_field = query["query_field"]
        # case insensitive contains search
        db_filter[collection_field] = {
            '$regex': query["query"], '$options': 'i'
        }

    all_medical_records_assigned_to_user = db[MEDICAL_RECORD_COLLECTION].find(db_filter)

    # pagination
    pagination_response = None
    if pagination:
        # set up sorting
        order_by = pagination["order_by"]
        order = pymongo.ASCENDING if pagination["order"] == 'asc' else pymongo.DESCENDING
        if order_by:
            all_medical_records_assigned_to_user = (
                all_medical_records_assigned_to_user.sort(order_by, order))

        # pagination
        page_number = pagination["page"]
        limit = pagination["off_set"]

        skip = (page_number - 1) * limit if page_number > 0 else 0

        all_medical_records_assigned_to_user = (
            all_medical_records_assigned_to_user.skip(skip).limit(limit))
        pagination_response = {
            "page": page_number,
            "results_per_page": limit,
            "total_results": all_medical_records_assigned_to_user.count(),
        }

    return all_medical_records_assigned_to_user, pagination_response


def get_medical_records_record_content(medical_record_id: str) -> list:
    """Get Record content for a given MedicalRecord

    Args:
        medical_record_id:

    Returns:
        List of MedicalRecords RecordContent
    """
    try:
        _filter = {
            MONGO_ID: ObjectId(medical_record_id),
        }
        project = {
            RECORD_CONTENT_PAGE_ID_KEY: 1,
            RECORD_CONTENT_PAGE: 1
        }
        raw_record_content = db[MEDICAL_RECORD_COLLECTION].find_one(_filter, project)
        return raw_record_content[RECORD_CONTENT]
    except Exception as e:
        medical_record_v2_logger.exception(e)
        raise Exception(e)


def get_medical_records_by_batch_id(batch_id: str) -> list:
    """Get Medical Records by Batch id

    Args:
        batch_id: data base id for a Batch.

    Returns:
        List of MedicalRecords as dicts
    """
    try:
        _filter = {
            BATCH_ID: ObjectId(batch_id),
        }
        raw_record_content = db[MEDICAL_RECORD_COLLECTION].find(_filter)
        return raw_record_content
    except Exception as e:
        medical_record_v2_logger.exception(e)
        raise Exception(e)


def is_valid_medical_record_id(medical_record_id: str, raise_exception: bool = False) -> bool:
    """Validate MedicalRecord id.

    Args:
        medical_record_id: data base id
        raise_exception: Defaults to None.
            If True will raise a ValidationError.

    Returns:
        True if the id is found. False if the id is NOT found.

    Raises:
        ValidationError({medical_record_id} is not a valid MedicalRecord id.)

    """
    try:
        medical_record_object_id = ObjectId(medical_record_id)
    except InvalidId:
        raise ValidationError(f"{medical_record_id} is not a valid MedicalRecord id.")

    is_valid = db[MEDICAL_RECORD_COLLECTION].find(
        {constant.MONGO_ID: medical_record_object_id},
        {constant.MONGO_ID: 1}
    )
    if is_valid.count():
        return True

    if raise_exception:
        raise ValidationError(f"{medical_record_object_id} is not a valid MedicalRecord id.")

    return False


def update_medical_record_dao(medical_record: dict) -> str or None:
    """Update MedicalRecord document in the patients collection

    Args:
        medical_record: dict representation of a MedicalRecord

    Returns:
        updated MedicalRecord id
    """
    try:
        medical_record_dao = generate_medical_record_dao(**medical_record)
        db_filter = {MONGO_ID: medical_record_dao.__getattribute__(MONGO_ID)}
        raw_encounters = db[MEDICAL_RECORD_COLLECTION].update_one(
            db_filter,
            {
                "$set": medical_record_dao.as_dao_dic()
            },
            upsert=True,

        )

        if raw_encounters.matched_count > 0:
            return medical_record_dao.__getattribute__(MONGO_ID)

        return None
    except Exception as error:
        medical_record_v2_logger.exception(error)
        raise Exception(error)
