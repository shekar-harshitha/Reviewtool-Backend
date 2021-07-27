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

from app.label_position.constants import BOUNDARY_START, BOUNDARY_END
from app.medical_record.constants import MEDICAL_RECORD_COLLECTION
from app.ocr.constants import PAGES_COLLECTION
from constants import LABEL_POSITION_COLLECTION, LABEL_COLLECTION, MODEL_MAPPING_COLLECTION
from manage import microservice_db as db
from logger import BaseLogger
from app.models import DAOAbstract, MONGO_ID, apply_pagination_to_query_cursor, models_wrapper
from app.batch.constants import BATCHES_COLLECTION

logger = BaseLogger('Batch Models')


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


@models_wrapper(
    logger=logger,
    msg='Add Batch',
    details=['year', 'plan', 'provider', 'customer', 'priority', 'type', 'batch_name']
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


@models_wrapper(logger=logger, msg='Get All Batches DAO')
def get_all_batches_daos(pagination: dict = None) -> (Generator, dict):
    """Get BatchDAO from batch collection

    Args:

    Returns:
        list of BatchDAO as dict and pagination values

    TODO: remove work around once db is cleaned of patient in the batches collection.
    """
    pagination_resp = {}
    batch_raw = db[BATCHES_COLLECTION].find({})
    pagination_resp['total_results'] = batch_raw.count()
    # apply pagination
    if pagination:
        batch_raw, pagination_resp = apply_pagination_to_query_cursor(pagination, batch_raw)
    # TECH DEBT FILTERING OUT UNUSED BATCHES INCORRECT DATA MODELS
    filtered_raw_batches = filtered_batch_daos(batch_raw)
    return filtered_raw_batches, pagination_resp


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
                logger.warning(
                    f"Improper Batch was found in the batch collection."
                    f"id: {raw_batch['_id']} contains filtered key {key}"
                )
                should_continue = True
                break

        if should_continue:
            continue

        yield raw_batch


@models_wrapper(logger=logger, msg='Get Batch By Id', details=['_id'])
def get_batch_dao_by_id(_id: str) -> dict:
    """Get Batch from batch collection by id

    Args:
        _id: Batch id

    Returns:
        BatchDAO as dict
    """
    batch_object_id = ObjectId(_id)
    db_filter = {MONGO_ID: batch_object_id}
    batch_raw = db[
        BATCHES_COLLECTION
    ].find_one(db_filter)
    return asdict(generate_batch(**batch_raw))


@models_wrapper(logger=logger, msg='Update Batch DAO')
def update_batch_dao(raw_batch: dict) -> str or None:
    """Update Batch document

    Args:
        raw_batch: dict representation of a batch

    Returns:
        updated id as a string
    """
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


@models_wrapper(logger=logger, msg='Is Valid Batch Id', details=['batch_id'])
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


@models_wrapper(logger=logger, msg='Get Batches By Batch Status IDs')
def get_batches_by_batch_status_ids(workflow_status_ids: list) -> list:
    """Get Batches by Workflow Status id

    Args:
        workflow_status_ids: Workflow Status id

    Returns:
        List of Batches
    """
    from app.batch_status.constants import BATCH_STATUS_COLLECTION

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


@models_wrapper(logger=logger, msg='Filter Batch Status Not in Correct Status')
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


@models_wrapper(
    logger=logger,
    msg='Get Batches for Newly Completed Medical Records',
    details=['completed_workflow_status_id', 'rejected_workflow_status_id']
)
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


@models_wrapper(logger=logger, msg='Get Batch Total Page Count', details=['batch_id'])
def get_batch_total_page_count(batch_id: str) -> int:
    """Gets total page count across batch

    Args:
        batch_id: batch id

    Returns:
        int
    """
    result = db[MEDICAL_RECORD_COLLECTION].aggregate([
        {"$match": {"batch_id": ObjectId(batch_id)}},
        {"$group": {
            "_id": "$batch_id",
            "count": {"$sum": "$total_pages"}
        }}
    ])
    return next(result, {'count': 0})['count']


@models_wrapper(logger=logger, msg='Get Batch Training Data', details=['batch_id', 'batch_name'])
def get_batch_training_data_dao(
        batch_id: str = None,
        batch_name: str = None
) -> Generator:
    """Get training data for batch

    Args:
        batch_id: ''
        batch_name: ''

    Returns:
        Generator: training data
    """
    if bool(batch_id) == bool(batch_name):
        resp = "Must supply one of either batch Id or batch name, but not both"
        logger.exception(resp)
        raise ValueError(resp)
    if batch_id:
        initial_match = {MONGO_ID: ObjectId(batch_id)}
    else:
        initial_match = {'batch_name': batch_name}
    aggregate = [
        # starting on the batches level
        {'$match': initial_match},
        {'$project': {
            'batch_id': '$_id',
        }},
        # mapping down to medical records level
        {'$lookup': {
            'from': MEDICAL_RECORD_COLLECTION,
            'localField': 'batch_id',
            'foreignField': 'batch_id',
            'as': 'medical_record_docs'
        }},
        {'$unwind': '$medical_record_docs'},
        {'$project': {
            'medical_record_id': '$medical_record_docs._id',
            'recordName': '$medical_record_docs.file_name',
        }},
        # mapping down to label positions level
        {'$lookup': {
            'from': LABEL_POSITION_COLLECTION,
            'localField': 'medical_record_id',
            'foreignField': 'medical_record_id',
            'as': 'label_position_docs'
        }},
        {'$unwind': '$label_position_docs'},
        {'$project': {
            'recordName': 1,
            # 'lp': '$label_position_docs._id', # Debugging off of LP
            # still deriving ...
            'is_valid': '$label_position_docs.is_valid',
            'locations': '$label_position_docs.locations',
            'locations_copy': '$label_position_docs.locations',
            'label_id': '$label_position_docs.label_id',
            'service': '$label_position_docs.service',
        }},
        # mapping down to label positions locations level
        {'$unwind': '$locations'},
        {'$project': {
            'recordName': 1,
            # 'lp': 1,
            'text': '$locations.value',
            'createdBy': '$locations.created_by',
            # still deriving ...
            'is_valid': 1,
            'locations_copy': 1,
            'label_id': 1,
            'service': 1,
            'locations': '$locations',
            'start_idx': '$locations.start_idx',
            'end_idx': '$locations.end_idx',
            'page_id': '$locations.page_id',
        }},
        # deriving isValid field logic:
        #   if is_valid = no:
        #       all locations isValid = no
        #   else if is_valid = null
        #       all locations isValid = null
        #   else if is_valid = yes:
        #       - for a list of locations the only isValid = yes location
        #           would be the first non-deleted location
        #       - all other locations would be no or null isValid:
        #           - it would be isValid=null if deleted is set to false
        #           - it would be isValid=no if deleted is set to true
        {'$project': {
            'recordName': 1,
            # 'lp': 1,
            'text': 1,
            'createdBy': 1,
            # still deriving ...
            'is_valid': 1,
            'locations': 1,
            'label_id': 1,
            'service': 1,
            'start_idx': 1,
            'end_idx': 1,
            'page_id': 1,
            'first_valid_location': {'$first':
                {'$filter': {
                    'input': '$locations_copy',
                    'as': 'locations_copy_ref',
                    'cond': {"$eq": ["$$locations_copy_ref.deleted", False]}
                }
            }},
        }},
        {'$project': {
            'recordName': 1,
            # 'lp': 1,
            'text': 1,
            'createdBy': 1,
            'isValid': {'$switch': {
                'branches': [
                    {
                        # 'rejected'
                        'case': {'$eq': ['$is_valid', 'no']},
                        'then': 'no'
                    },
                    {
                        # 'non-validated'
                        'case': {'$eq': [{'$ifNull': ['$is_valid', None]}, None]},
                        'then': None
                    },
                    {
                        # 'accepted label - chosen location'
                        'case': {'$and': [
                            {'$eq': ['$is_valid', 'yes']},
                            {'$eq': ['$locations.value', '$first_valid_location.value']},
                            {'$eq': ['$locations.start_idx', '$first_valid_location.start_idx']},
                            {'$eq': ['$locations.end_idx', '$first_valid_location.end_idx']},
                            {'$eq': ['$locations.created_by', '$first_valid_location.created_by']},
                            {'$eq': [{'$toString': '$locations.page_id'}, {'$toString': '$first_valid_location.page_id'}]},
                        ]},
                        'then': 'yes'
                    },
                    {
                        # 'accepted label - non-chosen location'
                        'case': {'$and': [
                            {'$eq': ['$is_valid', 'yes']},
                            {'$eq': ['$locations.deleted', False]},
                        ]},
                        'then': None
                    },
                    {
                        # 'accepted label - rejected location'
                        'case': {'$and': [
                            {'$eq': ['$is_valid', 'yes']},
                            {'$eq': ['$locations.deleted', True]},
                        ]},
                        'then': 'no'
                    },
                ],
                'default': None
            }},
            # still deriving ...
            'label_id': 1,
            'service': 1,
            'start_idx': 1,
            'end_idx': 1,
            'page_id': 1,
        }},
        # deriving the label name
        {'$lookup':
            {
                'from': LABEL_COLLECTION,
                'localField': 'label_id',
                'foreignField': MONGO_ID,
                'as': 'label_doc'
            }
        },
        {'$lookup':
            {
                'from': MODEL_MAPPING_COLLECTION,
                'localField': 'label_id',
                'foreignField': MONGO_ID,
                'as': 'icd_label_doc'
            }
        },
        {'$project': {
            'recordName': 1,
            # 'lp': 1,
            'isValid': 1,
            'text': 1,
            'createdBy': 1,
            'label': {
                '$switch': {
                    'branches': [
                        {
                            'case': {'$and': [{'$eq': ['$service', 'vr']}, {'$ne': ['$label_doc', []]}]},
                            'then': {'$arrayElemAt': ['$label_doc.label', 0]}
                        },
                        {
                            'case': {'$and': [{'$eq': ['$service', 'icd']}, {'$ne': ['$icd_label_doc', []]}]},
                            'then': {'$arrayElemAt': ['$icd_label_doc.icd_code', 0]}
                        },
                    ],
                    'default': ""
                },
            },
            'plan': {
                '$switch': {
                    'branches': [
                        {
                            'case': {'$and': [{'$eq': ['$service', 'icd']}, {'$ne': ['$icd_label_doc', []]}]},
                            'then': {'$arrayElemAt': ['$icd_label_doc.plan', 0]}
                        },
                    ],
                    'default': ""
                },
            },
            'cc': {
                '$switch': {
                    'branches': [
                        {
                            'case': {'$and': [{'$eq': ['$service', 'icd']}, {'$ne': ['$icd_label_doc', []]}]},
                            'then': {'$arrayElemAt': ['$icd_label_doc.cc', 0]}
                        },
                    ],
                    'default': ""
                },
            },
            'v21': {
                '$switch': {
                    'branches': [
                        {
                            'case': {'$and': [{'$eq': ['$service', 'icd']}, {'$ne': ['$icd_label_doc', []]}]},
                            'then': {'$arrayElemAt': ['$icd_label_doc.v21', 0]}
                        },
                    ],
                    'default': ""
                },
            },
            'v22': {
                '$switch': {
                    'branches': [
                        {
                            'case': {'$and': [{'$eq': ['$service', 'icd']}, {'$ne': ['$icd_label_doc', []]}]},
                            'then': {'$arrayElemAt': ['$icd_label_doc.v22', 0]}
                        },
                    ],
                    'default': ""
                },
            },
            'v23': {
                '$switch': {
                    'branches': [
                        {
                            'case': {'$and': [{'$eq': ['$service', 'icd']}, {'$ne': ['$icd_label_doc', []]}]},
                            'then': {'$arrayElemAt': ['$icd_label_doc.v23', 0]}
                        },
                    ],
                    'default': ""
                },
            },
            'v24': {
                '$switch': {
                    'branches': [
                        {
                            'case': {'$and': [{'$eq': ['$service', 'icd']}, {'$ne': ['$icd_label_doc', []]}]},
                            'then': {'$arrayElemAt': ['$icd_label_doc.v24', 0]}
                        },
                    ],
                    'default': ""
                },
            },
            'v05': {
                '$switch': {
                    'branches': [
                        {
                            'case': {'$and': [{'$eq': ['$service', 'icd']}, {'$ne': ['$icd_label_doc', []]}]},
                            'then': {'$arrayElemAt': ['$icd_label_doc.v05', 0]}
                        },
                    ],
                    'default': ""
                },
            },
            'type': '$service',
            # still deriving ...
            'start_idx': 1,
            'end_idx': 1,
            'page_id': 1,
        }},
        # updating start and end indices to be relative to the entire medical record rather than the page
        {'$lookup': {
            'from': PAGES_COLLECTION,
            'localField': 'page_id',
            'foreignField': MONGO_ID,
            'as': 'page_doc'
        }},
        {'$project': {
            '_id': 0,
            'recordName': 1,
            # 'lp': 1,
            'isValid': 1,
            'text': 1,
            'createdBy': 1,
            'label': 1,
            'plan': 1,
            'cc': 1,
            'v21': 1,
            'v22': 1,
            'v23': 1,
            'v24': 1,
            'v05': 1,
            'type': 1,
            'start': '$start_idx',
            'end': '$end_idx',
            'pageNumber': {'$arrayElemAt': ['$page_doc.page_number', 0]},
            'pageContent': '$page_doc.content',
        }},
    ]
    resp = db[BATCHES_COLLECTION].aggregate(aggregate)
    return resp
