# -*- coding: utf-8 -*-
"""v2.encounter.service.py

This module contains the business logic for encounters.
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List

from save_page.models import is_valid_page_id, is_page_linked_to_medical_record
from v2.ocr.service import get_ocr_pages
from workflow_mangement_view.models import is_valid_medical_record_id
from v2.label.service import (
    generate_label_by_label_name,
    generate_label,
    generate_label_location,
    Label,
)
from v2.label.models import is_valid_label_id, get_id_for_label_by_label_name
from v2.encounter import encounter_v2_logger
from v2.encounter.models import (
    add_encounter,
    get_encounter_dao_by_id,
    get_encounter_dao_by_medical_record_id,
    update_encounter
)


# Domain Schemas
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
    is_valid: bool = field(default=False)
    vr_recognition_labels: List[Label] = field(default_factory=list)
    vr_attestations: List[Attestation] = field(default_factory=list)
    icd_recognition_labels: List[Label] = field(default_factory=list)
    icd_attestations: List[Attestation] = field(default_factory=list)

    def update_is_valid(self, is_valid: bool) -> bool:
        self.is_valid = is_valid
        return True

    def get_position_page_id(self) -> (str, str):
        """Get position for current Encounter.

        Returns:
            (start OCRPage id, end OCRPage id)
        """
        positions = self.positions
        start_page_id = positions.start_page['locations'][0]['page_id']
        end_page_id = positions.end_page['locations'][0]['page_id']

        return start_page_id, end_page_id

    def get_label(self, label_id, is_icd_label: bool = False) -> Label:
        if is_icd_label:
            labels = self.icd_recognition_labels
        else:
            labels = self.vr_recognition_labels

        return next(label for label in labels if label.label_id == label_id)


def generate_encounter(
    medical_record_id: str,
    positions: dict,
    vr_recognition_labels: List[dict] = None,
    is_valid: bool = False,
    vr_attestations: List[dict] = None,
    icd_recognition_labels: List[dict] = None,
    icd_attestations: List[dict] = None,
    _id: str = -1,
) -> Encounter:
    """Generate Encounter"""
    if not vr_recognition_labels:
        vr_recognition_labels = []

    if not vr_attestations:
        vr_attestations = []

    if not icd_recognition_labels:
        icd_recognition_labels = []

    if not icd_attestations:
        icd_attestations = []

    return Encounter(
        medical_record_id=medical_record_id,
        positions=Position(**positions),
        is_valid=is_valid,
        vr_recognition_labels=[Label(**label) for label in vr_recognition_labels],
        vr_attestations=[Attestation(**attestation) for attestation in vr_attestations],
        icd_recognition_labels=[Label(**label) for label in icd_recognition_labels],
        icd_attestations=[Attestation(**attestation) for attestation in icd_attestations],
        _id=_id
    )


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
    """
    encounter_start_page_label = None
    encounter_end_page_label = None
    validated_labels = []
    valid_medical_record_id = (
        medical_record_id
        if is_valid_medical_record_id(medical_record_id, raise_exception=True)
        else None
    )

    if vr_recognition_labels:
        encounter_start_id = get_id_for_label_by_label_name("Encounter_Start")
        encounter_end_id = get_id_for_label_by_label_name("Encounter_End")

        for label in vr_recognition_labels:
            """TODO: 23209 if a label id shows up twice in this list raise exception"""
            label_id = label["label_id"]

            label_locations = label["locations"]
            valid_label_id = (
                label_id
                if is_valid_label_id(label_id, raise_exception=True)
                else None
            )
            for location in label_locations:
                page_id = location["page_id"]
                valid_page_id = is_valid_page_id(page_id, raise_exception=True)
                if not is_page_linked_to_medical_record(page_id, valid_medical_record_id):
                    encounter_v2_logger.exception(
                        f'page:{valid_page_id} does not belong to MedicalRecord:'
                        + f'{valid_medical_record_id}'
                    )
                    raise Exception

            validated_labels.append(
                generate_label(
                    valid_label_id,
                    label_locations
                )
            )

            if valid_label_id == encounter_start_id:
                encounter_start_page_label = generate_label(**label)

            if valid_label_id == encounter_end_id:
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
        valid_encounter_start_page_id = (
            encounter_start_page_id
            if is_valid_page_id(encounter_start_page_id, raise_exception=True)
            else None
        )
        if not is_page_linked_to_medical_record(
            valid_encounter_start_page_id,
            valid_medical_record_id
        ):
            raise Exception

        encounter_end_page_id = encounter_end_page["page_id"]
        encounter_end_start_idx = encounter_end_page["start_idx"]
        encounter_end_end_idx = encounter_end_page["end_idx"]
        valid_encounter_end_page_id = (
            encounter_end_page_id
            if is_valid_page_id(encounter_end_page_id, raise_exception=True)
            else None
        )
        if not is_page_linked_to_medical_record(valid_encounter_end_page_id, valid_medical_record_id):
            raise Exception

        encounter_start_page_label = generate_label_by_label_name(
            "Encounter_Start",
            encounter_start_page_id,
            encounter_start_start_idx,
            encounter_start_end_idx
        )
        encounter_end_page_label = generate_label_by_label_name(
            "Encounter_End",
            valid_encounter_end_page_id,
            encounter_end_start_idx,
            encounter_end_end_idx
        )

    encounter_id = add_encounter(
        valid_medical_record_id,
        asdict(encounter_start_page_label),
        asdict(encounter_end_page_label),
        [asdict(label) for label in validated_labels]
    )

    if encounter_id:
        encounter = get_encounter_by_id(encounter_id)
        return asdict(encounter)

    raise Exception


def get_encounter_by_id(_id: str, return_raw: bool = False) -> Encounter or dict:
    """Get encounter by id.

    Args:
        _id: Encounter id
        return_raw: return as dict

    Returns:
        Encounter
    """
    encounter_raw = get_encounter_dao_by_id(_id)
    if not encounter_raw:
        raise Exception(f"encounter id: {_id} does not exist")
    encounter = generate_encounter(**encounter_raw)
    if return_raw:
        return asdict(encounter)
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


def update_encounter_validation(
        encounter_id: str,
        is_valid: bool,
        label_id: str = None,
        is_icd_label: bool = False
) -> bool:
    """Update is_valid field for the encounter or label of a given Encounter if label_id is present.

    Args:
        encounter_id: Encounter id
        is_valid: value for is_valid
        label_id: default None, id for Label to update
        is_icd_label: defaults False, True when label_id is for ICD labels.

    Returns:
        True if encounter was updated.

    """
    encounter = get_encounter_by_id(encounter_id)
    if label_id:
        encounters_label = encounter.get_label(label_id, is_icd_label)
        encounters_label.update_is_valid(is_valid)
    else:
        encounter.update_is_valid(is_valid)

    encounter_updated = update_encounter(asdict(encounter))
    return encounter_updated


def get_ocr_text_for_encounter_id(medical_record_id: str, encounter_id: str):
    """Get all OCRPages for a given Encounter

    Args:
        medical_record_id: MedicalRecord id
        encounter_id: Encounter id

    Returns:
        OCRPages

    """
    encounter = get_encounter_by_id(encounter_id)
    start_page, end_page = encounter.get_position_page_id()
    ocr_pages = get_ocr_pages(start_page, end_page, medical_record_id)

    return [asdict(ocr_page) for ocr_page in ocr_pages]
