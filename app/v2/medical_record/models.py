# -*- coding: utf-8 -*-
"""v2.label.models.py

This module perform data CRUD base operations for the encounter collection.

TODO: 23209 clean up exception handling
"""
from bson.objectid import ObjectId
from bson.errors import InvalidId
from marshmallow import ValidationError

import constants as constant
from manage import microservice_db as db
from v2.medical_record.constants import (
    MEDICAL_RECORD_COLLECTION
)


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
