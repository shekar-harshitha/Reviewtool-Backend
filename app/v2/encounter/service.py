# -*- coding: utf-8 -*-
"""v2.encounter.service.py

This module contains the business logic
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List

from save_page.models import is_valid_page_id, is_page_linked_to_medical_record
from workflow_mangement_view.models import is_valid_medical_record_id
from v2.label.service import generate_label_by_label_name, generate_label, generate_label_location
from v2.label.models import is_valid_label_id, get_id_for_label_by_label_name
from v2.encounter import encounter_v2_logger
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
    is_valid: bool = field(default=False)


@dataclass
class Attestation:
    """Encounter Attestation Object"""
    user_id: str
    phase: str
    labels: List[Label]
    is_valid: bool = field(default=False)
    created_at: datetime = field(default_factory=datetime.now())


@dataclass
class Position:
    """Encounter Position Object"""
    start_page: Label
    end_page: Label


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
        medical_record_id: str,
        encounter_start_page: dict = None,
        encounter_end_page: dict = None,
        vr_recognition_labels: List[dict] = list
) -> dict:
    """Create an encounter.

    Create an encounter for a given medical record.

    When vr_recognition_labels are provided encounter_start_page and encounter_end_page must be
    present.
    else encounter_start_page and encounter_end_page must be populated.

    Args:
        medical_record_id: MedicalRecord id
        encounter_start_page: Page id
        encounter_end_page: Page id
        vr_recognition_labels: list of labels for vr_recognition

    Returns:
        dict - representation of an encounter.

    TODO: 23209 clean up exception handling
    Validate Medical Record

    if vr_recognition_labels has content.
        Validate given label id's exist in label collection
        Validate given page id's exist in the pages collection
        validate given page id's belong to given medical record
        Validate Encounter Start and Encounter End labels are present
        Populate encounter_start_page with data in labels
        Populate encounter_end_page with data in labels
    else
        Validate encounter encounter_start_page
        Validate encounter encounter_end_page
        Validate given page id's exist in the pages collection
        Validate given page id's belong to given medical record
        Create/Populate vr_label_recognition_labels with encounter_start_page
        Create/Populate vr_label_recognition_labels with encounter_end_page

    Insert into encounter collection
    """
    encounter_start_page_label = None
    encounter_end_page_label = None
    validated_labels = []
    valid_medical_record_id = is_valid_medical_record_id(medical_record_id, raise_exception=True)

    if vr_recognition_labels:
        encounter_start_id = get_id_for_label_by_label_name("Encounter_Start")
        encounter_end_id = get_id_for_label_by_label_name("Encounter_End")

        for label in vr_recognition_labels:
            """TODO: 23209 if a label id shows up twice in this list raise exception"""
            label_id = label["label_id"]

            label_locations = label["locations"]
            valid_label_id = is_valid_label_id(label_id, raise_exception=True)
            for location in label_locations:
                page_id = location["page_id"]
                valid_page_id = is_valid_page_id(page_id, raise_exception=True)
                if not is_page_linked_to_medical_record(page_id, medical_record_id):
                    encounter_v2_logger.exception(
                        f'page: {page_id} does not belong to MedicalRecord: {medical_record_id}'
                    )
                    raise Exception

            validated_labels.append(
                generate_label(
                    label_id,
                    label_locations
                )
            )

            if label_id == encounter_start_id:
                encounter_start_page_label = generate_label(**label)

            if label_id == encounter_end_id:
                encounter_end_page_label = generate_label(**label)

        if not encounter_end_page_label or not encounter_start_page_label:
            encounter_v2_logger.exception(
                "start and end labels must be present in vr_recognition_labels"
            )
            raise Exception

    else:
        encounter_start_page_id = encounter_start_page["page_id"]
        encounter_start_start_idx = encounter_start_page["start_idx"]
        encounter_start_end_idx = encounter_start_page["end_idx"]
        valid_encounter_start_page_id = is_valid_page_id(encounter_start_page_id,
                                                         raise_exception=True)
        if not is_page_linked_to_medical_record(encounter_start_page_id, medical_record_id):
            raise Exception

        encounter_end_page_id = encounter_end_page["page_id"]
        encounter_end_start_idx = encounter_end_page["start_idx"]
        encounter_end_end_idx = encounter_end_page["end_idx"]
        valid_encounter_end_page_id = is_valid_page_id(encounter_end_page_id,
                                                       raise_exception=True)
        if not is_page_linked_to_medical_record(encounter_end_page_id, medical_record_id):
            raise Exception

        encounter_start_page_label = generate_label_by_label_name(
            "Encounter_Start",
            encounter_start_page_id,
            encounter_start_start_idx,
            encounter_start_end_idx
        )
        encounter_end_page_label = generate_label_by_label_name(
            "Encounter_End",
            encounter_end_page_id,
            encounter_end_start_idx,
            encounter_end_end_idx
        )

    encounter_id = add_encounter(
        medical_record_id,
        asdict(encounter_start_page_label),
        asdict(encounter_end_page_label),
        [asdict(label) for label in validated_labels]
    )

    if encounter_id:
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
    encounter_raw = get_encounter_dao_by_id(_id)
    encounter = Encounter(**encounter_raw)
    return encounter


def get_encounters_by_medical_record_id(medical_record_id: str) -> List[dict]:
    """Get Encounters for a given MedicalRecord id.

    Args:
        medical_record_id: MedicalRecord id

    Returns:
        list of Encounters belonging to a given MedicalRecord.
    """
    if is_valid_medical_record_id(medical_record_id, raise_exception=True):
        raw_encounters = get_encounter_dao_by_medical_record_id(medical_record_id)
        return [
            asdict(Encounter(**encounter)) for encounter in raw_encounters
        ]

    raise Exception
