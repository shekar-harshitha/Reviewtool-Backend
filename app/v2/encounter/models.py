# -*- coding: utf-8 -*-
"""v2.encounter.models.py

This module perform data base operations.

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
    POSITIONS,
    START_PAGE_ID,
    END_PAGE_ID,
)


@dataclass
class LabelLocationDAO:
    """EncounterDAO Label Location Object"""
    page_id: ObjectId
    start_idx: int
    end_idx: int


@dataclass
class LabelDAO:
    """EncounterDAO Label Object"""
    label_id: str
    locations: List[LabelLocationDAO]
    name: str = field(default='')  # TODO: 23210 remove
    description: str = field(default='')  # TODO: 23210 remove


@dataclass
class AttestationDAO:
    """EncounterDAO Attestation Object"""
    user_id: ObjectId
    phase: ObjectId
    labels: List[LabelDAO]
    created_at: datetime = field(default_factory=datetime.now())


@dataclass
class PositionDAO:
    """EncounterDAO Position Object"""
    start_page_id: ObjectId
    end_page_id: ObjectId


@dataclass
class EncounterDAO:
    """EncounterDAO Object"""
    medical_record_id: ObjectId
    positions: PositionDAO
    _id: ObjectId = field(default=-1)
    vr_recognition_labels: List[LabelDAO] = field(default_factory=list)
    vr_attestations: List[AttestationDAO] = field(default_factory=list)
    icd_recognition_labels: List[LabelDAO] = field(default_factory=list)
    icd_attestations: List[AttestationDAO] = field(default_factory=list)

    def as_simple_dict(self):
        """Generate a dict with Object ids as strings for domain layer translation."""
        encounter = asdict(self)
        encounter[const.MONGO_ID] = str(encounter[const.MONGO_ID])
        encounter[MEDICAL_RECORD_ID] = str(encounter[MEDICAL_RECORD_ID])
        encounter[POSITIONS][START_PAGE_ID] = str(encounter[POSITIONS][START_PAGE_ID])
        encounter[POSITIONS][END_PAGE_ID] = str(encounter[POSITIONS][END_PAGE_ID])
        return encounter

    def as_dao_dic(self):
        """Generate a dict with _id removed if its set to -1 to store into the database"""
        encounter = asdict(self)
        if encounter[const.MONGO_ID] == -1:
            del encounter[const.MONGO_ID]
        return encounter


def add_encounter(
        medical_record_id: str,
        encounter_start_page_id: str,
        encounter_end_page_id: str,
        vr_recognition_labels: List[dict]
) -> str:
    """Add Encounter to the encounter collection

    Args:
        medical_record_id: MedicalRecord id
        encounter_start_page_id: start Page id
        encounter_end_page_id: end Page id

    Returns:
        objectId as string (hexadecimal)
    """
    try:
        encounter_position = PositionDAO(
            ObjectId(encounter_start_page_id),
            ObjectId(encounter_end_page_id)
        )
        encounter_dao = EncounterDAO(
            ObjectId(medical_record_id),
            encounter_position,
            vr_recognition_labels=[LabelDAO(**label) for label in vr_recognition_labels]
        )
        raw_encounter = encounter_dao.as_dao_dic()
        encounter_entry = microservice_db[
            const.ENCOUNTER_COLLECTION
        ].insert_one(raw_encounter)
        return str(encounter_entry.inserted_id)
    except Exception as error:
        encounter_v2_logger.exception(error)


def get_encounter_dao_by_id(_id: str) -> EncounterDAO:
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
        return EncounterDAO(**encounter_raw)
    except Exception as error:
        encounter_v2_logger.exception(error)


def get_encounter_dao_by_medical_record_id(medical_record_id: str) -> List[EncounterDAO]:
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
        return [EncounterDAO(**raw_encounter) for raw_encounter in raw_encounters]
    except Exception as error:
        encounter_v2_logger.exception(error)
