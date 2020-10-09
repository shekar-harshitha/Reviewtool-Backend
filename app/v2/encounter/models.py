# -*- coding: utf-8 -*-
"""v2.encounter.models.py

This module perform data CRUD base operations for the encounter collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List

from bson.objectid import ObjectId

import constants as const
from manage import microservice_db
from v2.encounter import encounter_v2_logger
from v2.encounter.constants import (
    MEDICAL_RECORD_ID,
)


@dataclass
class DAOAbstract:
    """Abstract for a DAO dataclass"""

    def as_dao_dic(self):
        """Generate a dict with _id removed if its set to -1 to store into the database"""
        encounter = asdict(self)
        if encounter[const.MONGO_ID] == -1:
            del encounter[const.MONGO_ID]
        return encounter


@dataclass
class LabelLocationDAO(DAOAbstract):
    """EncounterDAO Label Location Object"""
    page_id: ObjectId
    start_idx: int
    end_idx: int


@dataclass
class LabelDAO(DAOAbstract):
    """EncounterDAO Label Object"""
    label_id: ObjectId
    locations: List[LabelLocationDAO]
    is_valid: bool = field(default=False)


@dataclass
class AttestationDAO(DAOAbstract):
    """EncounterDAO Attestation Object"""
    user_id: ObjectId
    phase: ObjectId
    labels: List[LabelDAO]
    is_valid: bool = field(default=False)
    created_at: datetime = field(default_factory=datetime.now())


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
    is_valid: bool = field(default=False)
    _id: ObjectId or str = field(default=-1)
    vr_recognition_labels: List[LabelDAO] = field(default_factory=list)
    vr_attestations: List[AttestationDAO] = field(default_factory=list)
    icd_recognition_labels: List[LabelDAO] = field(default_factory=list)
    icd_attestations: List[AttestationDAO] = field(default_factory=list)


def generate_label_location(page_id: str, start_idx: int, end_idx: int) -> LabelLocationDAO:
    """Generate a LabelLocation DAO

    Args:
        page_id: database id
        start_idx: start index for label
        end_idx: end index for label

    Returns:
        LabelLocationDAO

    """
    return LabelLocationDAO(
        page_id=ObjectId(page_id),
        start_idx=start_idx,
        end_idx=end_idx
    )


def generate_label(label_id: str, locations: List[dict]) -> LabelDAO:
    """Generate Label

    Args:
        label_id: database id
        locations: list of LabelLocationDAO

    Returns:
        LabelDAO

    """
    return LabelDAO(
        label_id=ObjectId(label_id),
        locations=[LabelLocationDAO(**location) for location in locations]
    )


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
    is_valid: bool = False,
    vr_attestations: List[dict] = None,
    icd_recognition_labels: List[dict] = None,
    icd_attestations: List[dict] = None,
    _id: str = -1,
) -> EncounterDAO:
    """Generate EncounterDAO

    Args:
        medical_record_id: database id
        positions: PositionDAO as dict
        is_valid: bool
        vr_recognition_labels: list of Labels DAO as dicts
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
        positions=PositionDAO(**positions),
        is_valid=is_valid,
        vr_recognition_labels=[LabelDAO(**label) for label in vr_recognition_labels],
        vr_attestations=[AttestationDAO(**attestation) for attestation in vr_attestations],
        icd_recognition_labels=[LabelDAO(**label) for label in icd_recognition_labels],
        icd_attestations=[AttestationDAO(**attestation) for attestation in icd_attestations],
        _id=_id
    )


def add_encounter(
        medical_record_id: str,
        encounter_start_page: dict,
        encounter_end_page: dict,
        vr_recognition_labels: List[dict]
) -> str:
    """Add Encounter to the encounter collection

    Args:
        medical_record_id: MedicalRecord id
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
                "start_page": encounter_start_page,
                "end_page": encounter_end_page
            },
            vr_recognition_labels
        )
        raw_encounter = encounter_dao.as_dao_dic()
        encounter_entry = microservice_db[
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
        encounter_raw = microservice_db[
            const.ENCOUNTER_COLLECTION
        ].find_one(db_filter)
        return asdict(EncounterDAO(**encounter_raw))
    except Exception as error:
        encounter_v2_logger.exception(error)


def get_encounter_dao_by_medical_record_id(medical_record_id: str) -> List[dict]:
    """Get all Encounters for a given MedicalRecord id as a list of EncounterDAOs

    Args:
        medical_record_id: MedicalRecord id

    Returns:
        list of EcounterDAOs
    """
    try:
        medical_record_object_id = ObjectId(medical_record_id)
        db_filter = {MEDICAL_RECORD_ID: medical_record_object_id}
        raw_encounters = microservice_db[
            const.ENCOUNTER_COLLECTION
        ].find(db_filter)
        return list(raw_encounters)
    except Exception as error:
        encounter_v2_logger.exception(error)


def set_is_valid(encounter: dict) -> bool:
    """

    Args:
        encounter:

    Returns:

    """
    try:
        encounter_dao = generate_encounter(**encounter)
        db_filter = {const.MONGO_ID: encounter_dao.__getattribute__("_id")}
        raw_encounters = microservice_db[
            const.ENCOUNTER_COLLECTION
        ].update_one(
            db_filter,
            {
                "$set": encounter_dao.as_dao_dic()
            }
        )
        return raw_encounters.modified_count
    except Exception as error:
        encounter_v2_logger.exception(error)
        raise Exception
