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
    medical_record_id: ObjectId
    positions: PositionDAO
    _id: ObjectId = field(default=-1)
    vr_recognition_labels: List[LabelDAO] = field(default_factory=list)
    vr_attestations: List[AttestationDAO] = field(default_factory=list)
    icd_recognition_labels: List[LabelDAO] = field(default_factory=list)
    icd_attestations: List[AttestationDAO] = field(default_factory=list)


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
        start_page_location = LabelLocationDAO(
            page_id=ObjectId(encounter_start_page['locations'][0]["page_id"]),
            start_idx=encounter_start_page['locations'][0]["start_idx"],
            end_idx=encounter_start_page['locations'][0]["end_idx"]
        )
        start_page = LabelDAO(
            label_id=ObjectId(encounter_start_page['label_id']),
            locations=[start_page_location]
        )
        end_page_location = LabelLocationDAO(
            page_id=ObjectId(encounter_end_page['locations'][0]["page_id"]),
            start_idx=encounter_end_page['locations'][0]["start_idx"],
            end_idx=encounter_end_page['locations'][0]["end_idx"]
        )
        end_page = LabelDAO(
            label_id=ObjectId(encounter_end_page['label_id']),
            locations=[end_page_location]
        )
        encounter_position = PositionDAO(
            start_page=start_page,
            end_page=end_page
        )
        encounter_dao = EncounterDAO(
            ObjectId(medical_record_id),
            encounter_position,
            vr_recognition_labels=[
                LabelDAO(
                    label_id=ObjectId(label["label_id"]),
                    locations=[
                        LabelLocationDAO(
                            page_id=ObjectId(location["page_id"]),
                            start_idx=location["start_idx"],
                            end_idx=location["end_idx"]
                        ) for location in label["locations"]
                    ],
                    is_valid=label["is_valid"]
                ) for label in vr_recognition_labels
            ]
        )
        raw_encounter = encounter_dao.as_dao_dic()
        encounter_entry = microservice_db[
            const.ENCOUNTER_COLLECTION
        ].insert_one(raw_encounter)
        return str(encounter_entry.inserted_id)
    except Exception as error:
        encounter_v2_logger.exception(error)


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
