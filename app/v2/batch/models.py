# -*- coding: utf-8 -*-
"""v2.batch.models.py

This module perform data CRUD base operations for the batches collection.

TODO: 23209 clean up exception handling
"""
from collections import Generator
from dataclasses import dataclass, field, asdict

from bson.errors import InvalidId
from bson.objectid import ObjectId
from marshmallow import ValidationError

from manage import microservice_db as db
from v2.batch import batch_v2_logger
from v2.models import DAOAbstract, MONGO_ID
from v2.batch.constants import BATCHES_COLLECTION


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
        _id: default -1 if not yet added or validated

    Returns:
        BatchDAO
    """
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
    )


def add_batch(
    year: int,
    plan: str,
    provider: str,
    customer: str,
    priority: str,
    type: str,
    batch_name,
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

    Returns:
        ObjectId as string (hexadecimal)
    """
    try:
        batch_dao = generate_batch(
            year=year,
            plan=plan,
            provider=provider,
            customer=customer,
            priority=priority,
            batch_name=batch_name,
            type=type,
        )
        raw_batch = batch_dao.as_dao_dic()
        batch_entry = db[
            BATCHES_COLLECTION
        ].insert_one(raw_batch)
        return str(batch_entry.inserted_id)
    except Exception as error:
        batch_v2_logger.exception(error)
        raise Exception(error)


def get_all_batches_daos() -> Generator:
    """Get BatchDAO from batch collection

    Args:

    Returns:
        list of BatchDAO as dict

    TODO: remove work around once db is cleaned of patient in the batches collection.
    """
    try:
        batch_raw = db[BATCHES_COLLECTION].find({})
        # TECH DEBT FILTERING OUT UNUSED BATCHES INCORRECT DATA MODELS
        filtered_raw_batches = filtered_batch_daos(batch_raw)
        return filtered_raw_batches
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
