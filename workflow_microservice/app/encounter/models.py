# -*- coding: utf-8 -*-
"""app.encounter.models.py

This module perform data CRUD base operations for the encounter collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, field, asdict
from typing import List

from bson.errors import InvalidId
from bson.objectid import ObjectId
from marshmallow import ValidationError

import constants as const
from manage import microservice_db as db
from app.models import DAOAbstract, MONGO_ID
from app.encounter import encounter_v2_logger
from app.encounter.constants import MEDICAL_RECORD_ID, START_PAGE, END_PAGE



@dataclass
class EncounterDAO(DAOAbstract):
    """EncounterDAO Object"""
    medical_record_id: ObjectId or str
    is_valid: str = field(default=None)
    _id: ObjectId or str = field(default=-1)
    confidence_score: float = field(default=0)


def generate_encounter(
    medical_record_id: str,
    confidence_score: float = 0,
    is_valid: str = None,
    _id: str = -1,
    **kwargs
) -> EncounterDAO:
    """Generate EncounterDAO

    Args:
        medical_record_id: database id
        confidence_score: confidence score
        is_valid: string "yes" or "no"
        _id: defaults to -1 identifies a newly generated encounter

    Returns:
        EncounterDAO
    """
    return EncounterDAO(
        medical_record_id=ObjectId(medical_record_id),
        is_valid=is_valid,
        confidence_score=confidence_score,
        _id=_id
    )


def add_encounter(
        medical_record_id: str,
        confidence_score: float,
) -> str:
    """Add Encounter to the encounter collection

    Args:
        medical_record_id: MedicalRecord id
        confidence_score: VR confidence score threshold

    Returns:
        objectId as string (hexadecimal)
    """
    try:
        encounter_dao = generate_encounter(
            medical_record_id,
            confidence_score
        )
        raw_encounter = encounter_dao.as_dao_dic()
        encounter_entry = db[
            const.ENCOUNTER_COLLECTION
        ].insert_one(raw_encounter)
        return str(encounter_entry.inserted_id)
    except Exception as error:
        encounter_v2_logger.exception(error)
        raise Exception(error)


def get_encounter_dao_by_id(_id: str) -> dict:
    """Get encounter from the Encounter collection by id.

    Args:
        _id: Encounter id

    Returns:
        EncounterDAO
    """
    try:
        encounter_object_id = ObjectId(_id)
        db_filter = {const.MONGO_ID: encounter_object_id}
        encounter_raw = db[
            const.ENCOUNTER_COLLECTION
        ].find_one(db_filter)
        return asdict(generate_encounter(**encounter_raw))
    except Exception as error:
        encounter_v2_logger.exception(error)
        raise Exception(error)


def get_encounter_daos_by_medical_record_id(medical_record_id: str) -> List[dict]:
    """Get all Encounters for a given MedicalRecord id as a list of EncounterDAOs

    Args:
        medical_record_id: MedicalRecord id

    Returns:
        list of EcounterDAOs
    """
    try:
        medical_record_object_id = ObjectId(medical_record_id)
        db_filter = {MEDICAL_RECORD_ID: medical_record_object_id}
        raw_encounters = db[
            const.ENCOUNTER_COLLECTION
        ].find(db_filter)
        return [asdict(generate_encounter(**raw_encounter)) for raw_encounter in raw_encounters]
    except Exception as error:
        encounter_v2_logger.exception(error)
        raise Exception(error)


def update_encounter_dao(encounter: dict) -> str or None:
    """Update is_valid field on a given encounter

    Args:
        encounter: encounter dict

    Returns:
        True if updated
    """
    try:
        encounter_dao = generate_encounter(**encounter)
        db_filter = {const.MONGO_ID: encounter_dao.__getattribute__("_id")}
        raw_encounters = db[
            const.ENCOUNTER_COLLECTION
        ].update_one(
            db_filter,
            {
                "$set": encounter_dao.as_dao_dic()
            }
        )
        if raw_encounters.modified_count > 0:
            return encounter_dao.__getattribute__("_id")

        return None
    except Exception as error:
        encounter_v2_logger.exception(error)
        raise Exception(error)


def is_valid_encounter_id(encounter_id: str, raise_exception: bool = False) -> bool:
    """Validate MedicalRecord id.

    Args:
        encounter_id: data base id
        raise_exception: Defaults to None.
            If True will raise a ValidationError.

    Returns:
        True if the id is found. False if the id is NOT found.

    Raises:
        ValidationError({encounter_id} is not a valid Encounter id.)

    """
    try:
        encounter_object_id = ObjectId(encounter_id)
    except InvalidId:
        raise ValidationError(f"{encounter_id} is not a valid Object id.")

    is_valid = db[const.ENCOUNTER_COLLECTION].find(
        {MONGO_ID: encounter_object_id},
        {MONGO_ID: 1}
    )
    if is_valid.count():
        return True

    if raise_exception:
        raise ValidationError(f"{encounter_id} is not a valid Encounter id.")

    return False
