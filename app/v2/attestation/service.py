# -*- coding: utf-8 -*-
"""v2.attestation.service.py

This module contains the business logic for Attestation
"""
from dataclasses import dataclass, asdict
from typing import List

from authentication.models import is_valid_user_id
from v2.attestation.models import add_encounter_attestation, get_attestation_dao_by_id
from v2.label.service import Label


@dataclass
class Attestation:
    """Encounter Attestation Object"""
    _id: str
    labels: List[Label]
    user_id: str
    phase: str
    attestation_id: str
    type: str


def generate_attestation(
    user_id: str,
    phase: str,
    labels: list,
    attestation_id: str,
    type: str,
    _id: str = -1,
) -> Attestation:
    """Generate Attestation"""
    return Attestation(
        user_id=user_id,
        phase=phase,
        attestation_id=attestation_id,
        type=type,
        labels=[Label(**label) for label in labels],
        _id=_id
    )


def create_attestation(
    user_id: str,
    attestation_id: str,
    attestation_type: str,
    phase: str,
) -> list:
    """Create Attestation Object

    for attestation_type of `visit-recognition-validation`
        step-1
            - Validate attestation_id belongs to Medical record
            - Create a `step-1` Attestation for every Encounter, attestation must include.
                Encounter_Start and Encounter_End

        step-2
            - Validate attestation_id belongs to an Encounter
            - Create a `step-2` attestation for given Encounter, attestation should include.
                All Labels found from visit-recognition

        step-3
            - Validate attestation_id belongs to Medical record
            - Create a `step-3` Attestation for every Encounter, attestation must include.
                All Labels found from visit-recognition

    for attestation_type of `final-review`

        TODO: TBD

    Args:
        user_id: user creating the attestation.
        attestation_id: The id of the object we are creating attestation for.
        attestation_type: ENUM of attestation type
        phase: what action are we attesting to

    Returns:
        raw attestation
    """
    valid_user_id = (
        user_id
        if is_valid_user_id(user_id, raise_exception=True)
        else None
    )

    if attestation_type == 'visit-recognition-validation':
        attestation_ids = create_visit_recognition_validation_attestation(
            valid_user_id,
            attestation_id,
            phase
        )
    else:
        attestation_ids = create_final_review_attestation()

    return attestation_ids


def create_visit_recognition_validation_attestation(
    user_id: str,
    attestation_id: str,
    phase: str,
) -> List[str]:
    """Create Attestation for VR Validation"""
    from v2.encounter.service import (
        get_id_for_label_by_label_name,
        get_encounters_by_medical_record_id,
        get_encounter_by_id
    )

    attestations_ids = []
    if phase == 'step-1':
        # - Validate attestation_id belongs to Medical record
        # - Get all encounters for given Medical Record
        encounters_for_medical_record = get_encounters_by_medical_record_id(
            attestation_id, return_raw=False
        )

        encounter_start_id = get_id_for_label_by_label_name("Encounter_Start")
        encounter_end_id = get_id_for_label_by_label_name("Encounter_End")

        # - Create a `step-1` Attestation for every Encounter, attestation must include.
        #     Encounter_Start and Encounter_End
        for encounter in encounters_for_medical_record:
            encounter_start_label = encounter.get_label(encounter_start_id, False)
            encounter_end_label = encounter.get_label(encounter_end_id, False)
            encounters_labels_raw = [asdict(encounter_start_label), asdict(encounter_end_label)]
            attestation_id = add_encounter_attestation(
                attestation_type='visit-recognition-validation',
                user_id=user_id,
                encounter_id=encounter._id,
                step=phase,
                labels=encounters_labels_raw
            )

            if attestation_id:
                attestation = get_attestation_by_id(attestation_id)
                attestations_ids.append(attestation._id)

    elif phase == 'step-2':
        # - Validate attestation_id belongs to Encounter record
        encounter = get_encounter_by_id(attestation_id)

        # - Create a `step-3` Attestation for every Encounter, attestation must include.
        #     all VR Labels
        encounters_labels = encounter.get_labels(False)
        encounters_labels_raw = [asdict(label) for label in encounters_labels]
        attestation_id = add_encounter_attestation(
            attestation_type='visit-recognition-validation',
            user_id=user_id,
            encounter_id=encounter._id,
            step=phase,
            labels=encounters_labels_raw
        )

        if attestation_id:
            attestation = get_attestation_by_id(attestation_id)
            attestations_ids.append(attestation._id)

    elif phase == 'step-3':
        # - Validate attestation_id belongs to Medical record
        # - Get all encounters for given Medical Record
        encounters_for_medical_record = get_encounters_by_medical_record_id(
            attestation_id, return_raw=False
        )

        # - Create a `step-3` Attestation for every Encounter, attestation must include.
        #     all VR Labels
        for encounter in encounters_for_medical_record:
            encounters_labels = encounter.get_labels(False)
            encounters_labels_raw = [asdict(label) for label in encounters_labels]
            attestation_id = add_encounter_attestation(
                attestation_type='visit-recognition-validation',
                user_id=user_id,
                encounter_id=encounter._id,
                step=phase,
                labels=encounters_labels_raw
            )

            if attestation_id:
                attestation = get_attestation_by_id(attestation_id)
                attestations_ids.append(attestation._id)

    return attestations_ids


def create_final_review_attestation() -> str:
    """Create Attestation for Final Review"""
    pass


def get_attestation_by_id(_id: str, return_raw: bool = False) -> Attestation or dict:
    """Get Attestation by id

    Args:
        _id: Attestation id
        return_raw: return as dict

    Returns:
        Attestation
    """
    attestation_raw = get_attestation_dao_by_id(_id)
    if not attestation_raw:
        raise Exception(f"Attestation id: {_id} does not exist")

    attestation = generate_attestation(**attestation_raw)
    if return_raw:
        return asdict(attestation)

    return attestation
