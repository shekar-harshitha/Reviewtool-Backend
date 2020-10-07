# -*- coding: utf-8 -*-
"""v2.encounter.service.py

This module contains the business logic
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List

from save_page.models import is_valid_page_id
from workflow_mangement_view.models import is_valid_medical_record_id
from v2.encounter.models import (
    add_encounter,
    get_encounter_dao_by_id,
    get_encounter_dao_by_medical_record_id,
)


# Domain Schemas
@dataclass
class LabelLocation:
    """Encounter Label Location Object"""
    page_id: str
    start_idx: int
    end_idx: int


@dataclass
class Label:
    """Encounter Label Object"""
    label_id: str
    locations: List[LabelLocation]


@dataclass
class Attestation:
    """Encounter Attestation Object"""
    user_id: str
    phase: str
    labels: List[Label]
    created_at: datetime = field(default_factory=datetime.now())


@dataclass
class Position:
    """Encounter Position Object"""
    start_page_id: str
    end_page_id: str


@dataclass
class Encounter:
    """Encounter Object"""
    _id: str
    medical_record_id: str
    positions: Position
    vr_recognition_labels: List[Label] = field(default_factory=list)
    vr_attestations: List[Attestation] = field(default_factory=list)
    icd_recognition_labels: List[Label] = field(default_factory=list)
    icd_attestations: List[Attestation] = field(default_factory=list)


def create_encounter(
        medical_record_id: str, encounter_start_page_id: str, encounter_end_page_id: str
) -> dict:
    """Create an encounter.

    Validate that medical_record_id, encounter_start_page_id, and encounter_end_page_id are valid
    ids. Create an Encounter with the given arguments and return the new Encounter dict.
    Args:
        medical_record_id: MedicalRecord id
        encounter_start_page_id: Page id
        encounter_end_page_id: Page id

    Returns:
        asdict(Encounter)
    """
    ids_are_valid = (
        is_valid_medical_record_id(medical_record_id, raise_exception=True) and
        is_valid_page_id(encounter_start_page_id, raise_exception=True) and
        is_valid_page_id(encounter_end_page_id, raise_exception=True)
    )
    if ids_are_valid:
        encounter_id = add_encounter(
            medical_record_id,
            encounter_start_page_id,
            encounter_end_page_id
        )
        encounter = get_encounter_by_id(encounter_id)
        return asdict(encounter)

    raise Exception


def get_encounter_by_id(_id: str) -> Encounter:
    """Get encounter by id.

    Args:
        _id: Encounter id

    Returns:
        Encounter
    """
    encounter_dao = get_encounter_dao_by_id(_id)
    encounter = Encounter(**encounter_dao.as_simple_dict())
    return encounter


def get_encounters_by_medical_record_id(medical_record_id: str) -> List[dict]:
    """Get Encounters for a given MedicalRecord id.

    Args:
        medical_record_id: MedicalRecord id

    Returns:
        list of Encounters belonging to a given MedicalRecord.
    """
    if is_valid_medical_record_id(medical_record_id, raise_exception=True):
        encounter_daos = get_encounter_dao_by_medical_record_id(medical_record_id)
        return [
            asdict(Encounter(**encounter_dao.as_simple_dict())) for encounter_dao in encounter_daos
        ]

    raise Exception
