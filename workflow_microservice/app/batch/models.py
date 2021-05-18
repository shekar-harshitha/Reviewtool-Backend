# -*- coding: utf-8 -*-
"""app.batch.models.py

This module perform data CRUD base operations for the batches collection.

TODO: 23209 clean up exception handling
"""
from collections import Generator
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from operator import itemgetter
from typing import List

import pymongo
from bson.errors import InvalidId
from bson.objectid import ObjectId
from marshmallow import ValidationError

from app.medical_record.constants import MEDICAL_RECORD_COLLECTION
from manage import microservice_db as db
from app.batch import batch_v2_logger
from app.models import DAOAbstract, MONGO_ID, apply_pagination_to_query_cursor
from app.batch.constants import BATCHES_COLLECTION


@dataclass
class BatchDAO(DAOAbstract):
    """Batch DAO Object"""
    plan: str
    priority: str
    customer: str
    provider: str
    batch_name: str
    year: int
    _id: ObjectId or str = field(default=-1)
    type: str = field(default='')
    medical_records: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    time_stamp: datetime = field(default=None)


def generate_batch(
        year: int,
        plan: str,
        provider: str,
        customer: str,
        priority: str,
        batch_name: str,
        type: str = None,
        medical_records: list = None,
        metadata: dict = None,
        time_stamp: datetime = None,
        _id: str = -1,
        **kwargs
) -> BatchDAO:
    """Generate BatchDAO

    Args:
        year: plan year for batch
        plan: medical plan
        type: defaults to none plan type HCC, HXCC
        provider: customers customer
        customer: our customer
        priority: enum for priority values
        batch_name: Human readable batch identifier
        medical_records: list of MedicalRecord ids
        time_stamp: utc datetime for this batch
        _id: default -1 if not yet added or validated

    Returns:
        BatchDAO
    """
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)

    if not medical_records:
        medical_records = []

    return BatchDAO(
        year=year,
        plan=plan,
        provider=provider,
        customer=customer,
        priority=priority,
        batch_name=batch_name,
        _id=_id,
        type=type or '',
        medical_records=[ObjectId(_id) for _id in medical_records],
        metadata=metadata,
        time_stamp=time_stamp
    )


def add_batch(
        year: int,
        plan: str,
        provider: str,
        customer: str,
        priority: str,
        type: str,
        batch_name: str,
        time_stamp: datetime = None
) -> str:
    """Add Batch to the batch collection

    Args:
        year: plan year for batch
        plan: type
        provider: customers customer
        customer: our customer
        priority: enum for priority
        type: defaults to none plan type HCC, HXCC
        batch_name: Human readable batch identifier
        medical_records: default None or List of MedicalRecordIds
        time_stamp: UTC datetime of batch

    Returns:
        ObjectId as string (hexadecimal)
    """
    try:
        time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)
        batch_dao = generate_batch(
            year=year,
            plan=plan,
            provider=provider,
            customer=customer,
            priority=priority,
            batch_name=batch_name,
            type=type,
            time_stamp=time_stamp
        )
        raw_batch = batch_dao.as_dao_dic()
        batch_entry = db[
            BATCHES_COLLECTION
        ].insert_one(raw_batch)
        return str(batch_entry.inserted_id)
    except Exception as error:
        batch_v2_logger.exception(error)
        raise Exception(error)


def get_all_batches_daos(pagination: dict = None) -> (Generator, dict):
    """Get BatchDAO from batch collection

    Args:

    Returns:
        list of BatchDAO as dict and pagination values

    TODO: remove work around once db is cleaned of patient in the batches collection.
    """
    try:
        pagination_resp = {}
        batch_raw = db[BATCHES_COLLECTION].find({})
        pagination_resp['total_results'] = batch_raw.count()
        # apply pagination
        if pagination:
            batch_raw, pagination_resp = apply_pagination_to_query_cursor(pagination, batch_raw)
        # TECH DEBT FILTERING OUT UNUSED BATCHES INCORRECT DATA MODELS
        filtered_raw_batches = filtered_batch_daos(batch_raw)
        return filtered_raw_batches, pagination_resp
    except Exception as error:
        batch_v2_logger.exception(error)
        raise Exception(error)


def filtered_batch_daos(raw_batch_daos: list) -> Generator:
    """Generator of filtered batches

    Args:
        raw_batch_daos: list of raw_Batches

    Returns:
        generator of filtered raw_batch_daos
    """
    keys_to_filter = ('patients', 'localmetaData', 'batchID')
    for raw_batch in raw_batch_daos:
        should_continue = False
        for key in keys_to_filter:
            if key in raw_batch:
                batch_v2_logger.warning(
                    f"Improper Batch was found in the batch collection."
                    f"id: {raw_batch['_id']} contains filtered key {key}"
                )
                should_continue = True
                break

        if should_continue:
            continue

        yield raw_batch


def get_batch_dao_by_id(_id: str) -> dict:
    """Get Batch from batch collection by id

    Args:
        _id: Batch id

    Returns:
        BatchDAO as dict
    """
    try:
        batch_object_id = ObjectId(_id)
        db_filter = {MONGO_ID: batch_object_id}
        batch_raw = db[
            BATCHES_COLLECTION
        ].find_one(db_filter)
        return asdict(generate_batch(**batch_raw))
    except Exception as error:
        batch_v2_logger.exception(error)
        raise Exception(error)


def update_batch_dao(raw_batch: dict) -> str or None:
    """Update Batch document

    Args:
        raw_batch: dict representation of a batch

    Returns:
        updated id as a string
    """
    try:
        batch_dao = generate_batch(**raw_batch)
        db_filter = {MONGO_ID: batch_dao.__getattribute__("_id")}
        raw_encounters = db[
            BATCHES_COLLECTION
        ].update_one(
            db_filter,
            {
                "$set": batch_dao.as_dao_dic()
            }
        )
        if raw_encounters.modified_count > 0:
            return batch_dao.__getattribute__("_id")

        return None
    except Exception as error:
        batch_v2_logger.exception(error)
        raise Exception(error)


def is_valid_batch_id(batch_id: str, raise_exception: bool = False) -> bool:
    """Validate Batch id.

    Args:
        batch_id: data base id
        raise_exception: Defaults to None.
            If True will raise a ValidationError.

    Returns:
        True if the id is found. False if the id is NOT found.

    Raises:
        ValidationError({batch_id} is not a valid Batch id.)
    """
    try:
        batch_object_id = ObjectId(batch_id)
    except InvalidId:
        raise ValidationError(f"{batch_id} is not a valid Batch id.")

    is_valid = db[BATCHES_COLLECTION].find(
        {MONGO_ID: batch_object_id},
        {MONGO_ID: 1}
    )
    if is_valid.count():
        return True

    if raise_exception:
        raise ValidationError(f"{batch_object_id} is not a valid Batch id.")

    return False


def get_batches_by_batch_status_ids(workflow_status_ids: list) -> list:
    """Get Batches by Workflow Status id

    Args:
        workflow_status_ids: Workflow Status id

    Returns:
        List of Batches
    """
    from app.batch_status.constants import BATCH_STATUS_COLLECTION
    try:
        # get all Batches status with sorted state history.
        pipeline = [
            {
                "$unwind": "$state_history",
            },
            {
                "$sort": {"state_history.time_stamp": -1}
            },
            {
                "$group": {
                    "_id": "$_id",
                    "batch_id": {'$first': '$batch_id'},
                    "state_history": {'$push': {'$ifNull': ['$state_history', None]}}
                }
            }
        ]
        batch_status = db[BATCH_STATUS_COLLECTION].aggregate(pipeline)
        filtered_batches = filter_batch_status_not_in_correct_status(
            batch_status, workflow_status_ids)

        # Get batch ids from filtered batches
        batch_ids = [ObjectId(raw_batch_status["batch_id"]) for raw_batch_status in
                     filtered_batches]

        # Search for Batches in Batches collection by Id
        _filter = {
            MONGO_ID: {
                "$in": batch_ids,
            }
        }
        batches = db[BATCHES_COLLECTION].find(_filter)
        return batches

    except Exception as error:
        batch_v2_logger.exception(error)
        raise Exception(error)


def filter_batch_status_not_in_correct_status(
        raw_batch_status: List[dict],
        workflow_status_ids: List[str]
) -> Generator:
    """Filtered Batches status

    Args:
        raw_batch_status: Pymongo Generator
        workflow_status_ids: Workflow Status ids to check against

    Returns:
        Yields Batch Status with the correct workflow status
    """
    # loop over batches
    for batch in raw_batch_status:
        # grab first state from sorted state history object
        current_state = batch["state_history"][0]["state"]

        # check if current state matches id in workflow_status_ids and yield if it does.
        for workflow_status_id in workflow_status_ids:
            if ObjectId(workflow_status_id) == ObjectId(current_state):
                yield batch


def get_batches_for_newly_completed_medical_records(completed_workflow_status_id: str, rejected_workflow_status_id: str) -> str:
    """Get Batches IDs with newly completed Medical Records

    Args:
        completed_workflow_status_id: uuid for completed workflow label
        rejected_workflow_status_id: uuid for rejected workflow label

    Returns:
        list
    """
    from app.batch_status.constants import (
        BATCH_STATUS_COLLECTION,
    )
    new_completed_batches = db[
            BATCH_STATUS_COLLECTION
        ].aggregate([
        { 
            "$match": { 
                "state_history.state": { "$nin": [ObjectId(completed_workflow_status_id)]} 
            }
        },
        {
            "$lookup":{
                "from": "batches",
                "localField": "batch_id",
                "foreignField": "_id",
                "as": "batches"
            }
        },
        { "$unwind": "$batches" },
        { 
            "$project": {
                "_id": {
                    "_id": "$batch_id",
                    "numberOfMedicalRecords": { "$size": "$batches.medical_records" }
                }
            }
        },
        {
            "$lookup":{
                "from": "patients",
                "localField": "_id._id",
                "foreignField": "batch_id",
                "as": "patients"
            }
        },
        { "$unwind": "$patients" },
        { 
            "$match": { 
                "patients.state_id": { "$in": [ObjectId(completed_workflow_status_id), ObjectId(rejected_workflow_status_id)] } 
            }
        },
        { 
            "$group": {
                "_id": "$patients.batch_id",
                "numberOfMedicalRecords": { "$first": "$_id.numberOfMedicalRecords" },
                "numberOfMedicalRecordsByStatus": { "$sum": 1 },
            }
        },
        { 
            "$project": { 
                "match": { "$eq": [ "$numberOfMedicalRecords", "$numberOfMedicalRecordsByStatus" ] } 
            }
        },
        { "$match": { "match": True } },
    ])
    return new_completed_batches


def get_batch_total_page_count(batch_id: str) -> int:
    """Gets total page count across batch

    Args:
        batch_id: batch id

    Returns:
        int
    """
    result = db[MEDICAL_RECORD_COLLECTION].aggregate([
        {"$match": {"batch_id": batch_id}},
        {"$group": {
            "_id": "$batch_id",
            "count": {"$sum": "$total_pages"}
        }}
    ])
    return next(result, {'count': 0})['count']
