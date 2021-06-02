# -*- coding: utf-8 -*-
"""app.label.models.py

This module perform data CRUD base operations for the encounter collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import List

from bson.objectid import ObjectId
from bson.errors import InvalidId
from marshmallow import ValidationError

import constants as constant
from manage import microservice_db as db


# Domain Schemas
from app.label import label_v2_logger


@dataclass
class LabelLocationDAO:
    """Encounter Label Location DAO Object"""
    page_id: str or ObjectId
    start_idx: int
    end_idx: int
    value: str = field(default='')
    created_by: str = field(default=None)
    deleted: bool = field(default=False)
    time_stamp: datetime = field(default=None)


@dataclass
class LabelDAO:
    """Encounter Label DAO Object"""
    label_id: str or ObjectId
    locations: List[LabelLocationDAO]
    deleted: bool = field(default=False)
    is_valid: bool = field(default=False)
    time_stamp: datetime = field(default=None)


def get_id_for_label_by_label_name(label_name: str) -> str:
    """Get label from label collection by label name"""
    label_id = db[constant.LABEL_COLLECTION].find_one(
        {constant.LABEL: label_name},
        {constant.MONGO_ID: 1}
    )
    return str(label_id[constant.MONGO_ID])


def generate_label_location(page_id, start_idx, end_idx, **kwargs) -> LabelLocationDAO:
    """Generate an instance of a LabelLocation data class"""
    kwargs['time_stamp'] = kwargs.get('time_stamp') if kwargs.get('time_stamp') is not None else datetime.now(tz=timezone.utc)
    return LabelLocationDAO(
        page_id=ObjectId(page_id),
        start_idx=start_idx,
        end_idx=end_idx,
        **kwargs
    )


def generate_label(
    label_id: str or ObjectId,
    locations: list = None,
    deleted: bool = False,
    is_valid: bool = False,
    time_stamp: datetime = None,
) -> LabelDAO:
    """Generate an instance of a Label data class"""
    if not locations:
        locations = []

    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)

    return LabelDAO(
        label_id=ObjectId(label_id),
        locations=[generate_label_location(**location) for location in locations],
        deleted=deleted,
        is_valid=is_valid,
        time_stamp=time_stamp
    )


def is_valid_label_id(label_id: str, raise_exception: bool = False) -> bool:
    """Validate Label id exist.

    Args:
        label_id: data base id
        raise_exception: Defaults to None.
            If True will raise a ValidationError.

    Returns:
        True if the id is found. False if the id is NOT found.

    Raises:
        ValidationError({medical_record_id} is not a valid MedicalRecord id.)

    """
    try:
        label_object_id = ObjectId(label_id)
    except InvalidId:
        raise ValidationError(f"{label_id} is not a valid Object id.")

    is_valid = db[constant.LABEL_COLLECTION].find(
        {constant.MONGO_ID: label_object_id},
        {constant.MONGO_ID: 1}
    )
    if is_valid.count():
        return True

    if raise_exception:
        raise ValidationError(f"{label_object_id} is not a valid label id.")

    return False


def get_all_label_daos() -> list:
    """Get All LabelMetaData"""
    try:
        raw_labels = db[constant.LABEL_COLLECTION].find()
        return raw_labels
    except Exception as error:
        label_v2_logger.exception(error)
        raise Exception


def get_label_dao_by_id(label_id: str, raise_exception=False) -> dict or False:
    """Get label meta data by id

    Args:
        label_id: Label id
        raise_exception: default to False should raise exception if not found

    Returns:
        raw labelMetaData
    """
    try:
        label_object_id = ObjectId(label_id)
    except InvalidId:
        raise ValidationError(f"{label_id} is not a valid MedicalRecord id.")

    try:
        raw_label = db[constant.LABEL_COLLECTION].find_one({constant.MONGO_ID: label_object_id})

        if raw_label:
            return raw_label

        if raise_exception:
            raise ValidationError(f"{label_object_id} is not a valid MedicalRecord id.")

        return False
    except Exception as error:
        label_v2_logger.exception(error)
        raise Exception(error)
