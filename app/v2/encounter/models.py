# -*- coding: utf-8 -*-
"""v2.encounter.models.py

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
from v2.attestation.models import AttestationDAO, generate_attestation_dao
from v2.models import DAOAbstract, MONGO_ID
from v2.encounter import encounter_v2_logger
from v2.encounter.constants import MEDICAL_RECORD_ID, START_PAGE, END_PAGE
from v2.label.models import LabelDAO, generate_label


@dataclass
class PositionDAO(DAOAbstract):
    """EncounterDAO Position Object"""
    start_page: LabelDAO
    end_page: LabelDAO


@dataclass
class EncounterDAO(DAOAbstract):
    """EncounterDAO Object"""
    medical_record_id: ObjectId or str
    positions: PositionDAO
    is_valid: str = field(default=None)
    _id: ObjectId or str = field(default=-1)
    vr_recognition_labels: List[LabelDAO] = field(default_factory=list)
    vr_attestations: List[AttestationDAO] = field(default_factory=list)
    icd_recognition_labels: List[LabelDAO] = field(default_factory=list)
    icd_attestations: List[AttestationDAO] = field(default_factory=list)
    confidence_score: float = field(default=0)


def generate_position(start_page: dict, end_page: dict) -> PositionDAO:
    """Generate PositionDAO

    Args:
        start_page: Label as dict
        end_page: Label as dict

    Returns:
        PositionDAO

    """
    return PositionDAO(
        start_page=generate_label(**start_page),
        end_page=generate_label(**end_page)
    )


def generate_encounter(
    medical_record_id: str,
    positions: dict,
    vr_recognition_labels: List[dict] = None,
    confidence_score: float = 0,
    is_valid: str = None,
    vr_attestations: List[dict] = None,
    icd_recognition_labels: List[dict] = None,
    icd_attestations: List[dict] = None,
    _id: str = -1,
    **kwargs
) -> EncounterDAO:
    """Generate EncounterDAO

    Args:
        medical_record_id: database id
        positions: PositionDAO as dict
        vr_recognition_labels: list of Labels DAO as dicts
        confidence_score: confidence score
        is_valid: string "yes" or "no"
        vr_attestations:  list of AttestationDAO as dicts
        icd_recognition_labels: list of Labels DAO as dicts
        icd_attestations: list of AttestationDAO as dicts
        _id: defaults to -1 identifies a newly generated encounter

    Returns:
        EncounterDAO
    """
    if not vr_recognition_labels:
        vr_recognition_labels = []

    if not vr_attestations:
        vr_attestations = []

    if not icd_recognition_labels:
        icd_recognition_labels = []

    if not icd_attestations:
        icd_attestations = []

    return EncounterDAO(
        medical_record_id=ObjectId(medical_record_id),
        positions=generate_position(**positions),
        is_valid=is_valid,
        vr_recognition_labels=[generate_label(**label) for label in vr_recognition_labels],
        vr_attestations=[
            generate_attestation_dao(**attestation) for attestation in vr_attestations
        ],
        icd_recognition_labels=[generate_label(**label) for label in icd_recognition_labels],
        icd_attestations=[
            generate_attestation_dao(**attestation) for attestation in icd_attestations
        ],
        confidence_score=confidence_score,
        _id=_id
    )


def add_encounter(
        medical_record_id: str,
        confidence_score: float,
        encounter_start_page: dict,
        encounter_end_page: dict,
        vr_recognition_labels: List[dict],
) -> str:
    """Add Encounter to the encounter collection

    Args:
        medical_record_id: MedicalRecord id
        confidence_score: VR confidence score threshold
        encounter_start_page: Encounter_Start Label dict representation
        encounter_end_page: Encounter_End Label dict representation
        vr_recognition_labels: list of Labels dict representation

    Returns:
        objectId as string (hexadecimal)
    """
    try:
        encounter_dao = generate_encounter(
            medical_record_id,
            {
                START_PAGE: encounter_start_page,
                END_PAGE: encounter_end_page
            },
            vr_recognition_labels,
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
        return list(raw_encounters)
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
