# -*- coding: utf-8 -*-
"""v2.attestation.service.py

This module contains the business logic for Attestation
"""
from v2.attestation import attestation_v2_logger

from dataclasses import dataclass, asdict, field
from typing import List

from authentication.models import is_valid_user_id
from v2.attestation.constants import (
    ENTITY_ID,
    USER_ID,
    TYPE,
    REJECT_VALIDATION_TYPE,
    REINSTATE_TYPE,
    ASSIGNED_TO_ID,
    COMMENT, SOFT_REJECT_TYPE,
)
from v2.attestation.models import (
    add_encounter_attestation,
    get_attestation_dao_by_id,
    get_attestation_dao_by_meta_data,
    add_missing_entity_attestation,
    add_medical_record_attestation,
    add_delete_icd_label_attestation,
    add_update_icd_label_attestation, add_add_icd_label_attestation, create_attestation_dao,
)
from v2.encounter_status.service import add_or_update_encounter_status
from v2.errors import EntityNotFound
from v2.label.service import Label
from v2.medical_record.service import (
    update_medical_record_by_id, start_icd_extraction
)


@dataclass
class Attestation:
    """Encounter Attestation Object"""
    _id: str
    labels: List[Label]
    encounter_ids: List[str]
    user_id: str
    phase: str
    entity_id: str
    comment: str
    type: str
    reason: str
    assigned_to: str = field(default=None)


def generate_attestation(
    _id: str,
    user_id: str,
    phase: str,
    labels: list,
    encounter_ids: list,
    entity_id: str,
    type: str,
    comment: str = '',
    reason: str = '',
    **kwargs
) -> Attestation:
    """Generate Attestation"""
    return Attestation(
        user_id=user_id,
        phase=phase,
        entity_id=entity_id,
        type=type,
        labels=[Label(**label) for label in labels],
        encounter_ids=[str(encounter_id) for encounter_id in encounter_ids],
        comment=comment,
        reason=reason,
        _id=_id,
        **kwargs
    )


def update_medical_record_status_by_workflow_status(status: str, entity_id: str, valid_user_id):
    '''Update medical record status by workflow status'''
    from workflow.models import workflow_id_from_workflow_collection
    from v2.medical_record_status.service import update_medical_record_status_by_id
    workflow_status_id = str(workflow_id_from_workflow_collection(status)["_id"])
    update_medical_record_status_by_id(
        workflow_status_id,
        entity_id,
        valid_user_id
    )

    # update medical record state id
    try:
        update_medical_record_by_id(
            medical_record_id=entity_id,
            state_id=workflow_status_id,
        )
    except:
        attestation_v2_logger.info("Unable to update medical record {} state id {}".format(entity_id, workflow_status_id))


def create_attestation(
    user_id: str,
    entity_id: str,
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
            - Create a `step-3` Attestation for the Medical record.

    for attestation_type of `final-review`

        TODO: TBD

    Args:
        user_id: user creating the attestation.
        entity_id: The id of the object we are creating attestation for.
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

    status = None
    if attestation_type == 'visit-recognition-validation':
        attestation_ids = create_visit_recognition_validation_attestation(
            valid_user_id, entity_id, phase)
        if phase == "step-3":
            status = "VR Validation Complete"
    else:
        attestation_ids = create_final_review_attestation(
            valid_user_id, entity_id, phase)
        if phase == "step-2":
            status = "Complete"

    if status:
        update_medical_record_status_by_workflow_status(status, entity_id, valid_user_id)

    if status == "VR Validation Complete":
        # Start ICD extraction on entity_id {Medical Record Id}
        icd_extraction_invoked = start_icd_extraction(entity_id)
        if icd_extraction_invoked == False:
            update_medical_record_status_by_workflow_status("Complete", entity_id, valid_user_id)

    return attestation_ids


def create_visit_recognition_validation_attestation(
    user_id: str,
    entity_id: str,
    phase: str,
) -> (List[str], str):
    """Create Attestation for VR Validation

    Args:
        user_id: User id
        entity_id: Entity User is Attesting too
        phase: Phase of VR Validation

    Returns:
        List of attestation ids, state to move
    """
    from v2.encounter.service import (
        get_id_for_label_by_label_name,
        get_encounters_by_medical_record_id,
        get_encounter_by_id
    )
    from workflow.models import workflow_id_from_workflow_collection

    attestations_ids = []
    if phase == 'step-1':
        # - Validate entity_id belongs to Medical record
        # - Get all encounters for given Medical Record
        encounters_for_medical_record = get_encounters_by_medical_record_id(
            entity_id, return_raw=False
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
                attestation_type='visit-recognition-validation', user_id=user_id,
                entity_id=encounter._id, phase=phase, labels=encounters_labels_raw)

            if attestation_id:
                attestation = get_attestation_by_id(attestation_id)
                attestations_ids.append(str(attestation._id))

    elif phase == 'step-2':
        # - Validate entity_id belongs to Encounter record
        encounter = get_encounter_by_id(entity_id)

        # - Create a `step-2` Attestation for the Encounter, attestation must include.
        #     all VR Labels
        encounters_labels = encounter.get_labels(is_icd_labels=False)
        encounters_labels_raw = [asdict(label) for label in encounters_labels]

        attestations_id = add_encounter_attestation(
            attestation_type='visit-recognition-validation',
            user_id=user_id, entity_id=encounter._id,
            phase=phase, labels=encounters_labels_raw
        )

        if attestations_id:
            attestation = get_attestation_by_id(attestations_id)
            attestations_ids.append(str(attestation._id))

            # Update encounter status to complete
            new_workflow_id = str(workflow_id_from_workflow_collection("Complete")["_id"])
            add_or_update_encounter_status(
                new_workflow_id,
                encounter._id,
                'vr'
            )

    elif phase == 'step-3':
        # - Validate entity_id belongs to Medical record
        from v2.medical_record.service import get_medical_record_by_id
        medical_record = get_medical_record_by_id(entity_id)

        # - Get all encounters for given Medical Record
        encounters_for_medical_record = get_encounters_by_medical_record_id(
            medical_record._id, return_raw=False
        )

        # - Create a `step-3` Attestation for the Medical Record.
        attestations_id = add_medical_record_attestation(
            attestation_type='visit-recognition-validation',
            encounter_ids=[encounter._id for encounter in encounters_for_medical_record],
            user_id=user_id, entity_id=medical_record._id,
            phase=phase
        )

        if attestations_id:
            attestation = get_attestation_by_id(attestations_id)
            attestations_ids.append(str(attestation._id))


    return attestations_ids


def create_final_review_attestation(
    user_id: str,
    entity_id: str,
    phase: str,
) -> List[str]:
    """Create Attestation for Final Review

    Args:
        user_id: User taking action
        entity_id: Entity User is making attestation for
        phase: phase user is in.

    Returns:

    """
    from workflow.models import workflow_id_from_workflow_collection
    from v2.reporting.service import create_encounter_report_icd_entry
    from v2.encounter.service import (
        get_encounters_by_medical_record_id,
        get_encounter_by_id
    )

    attestations_ids = []
    if phase == 'step-1':
        # - Validate entity_id belongs to an EncounterMedical record
        encounter = get_encounter_by_id(entity_id)

        # - Create a `step-1` Attestation for the Encounter, attestation must include.
        #     all valid ICD Labels
        encounters_labels = encounter.get_valid_labels(is_icd_labels=True)

        encounters_labels_raw = [asdict(label) for label in encounters_labels]

        attestations_id = add_encounter_attestation(
            attestation_type='final-review',
            user_id=user_id, entity_id=encounter._id,
            phase=phase, labels=encounters_labels_raw
        )

        if attestations_id:
            create_encounter_report_icd_entry(encounter._id)
            attestation = get_attestation_by_id(attestations_id)
            attestations_ids.append(str(attestation._id))

            # Update encounter status to complete
            new_workflow_id = str(workflow_id_from_workflow_collection("Complete")["_id"])
            add_or_update_encounter_status(
                new_workflow_id,
                encounter._id,
            )
    elif phase == 'step-2':
        # - Validate entity_id belongs to Medical record
        from v2.medical_record.service import get_medical_record_by_id
        medical_record = get_medical_record_by_id(entity_id)

        # - Get all encounters for given Medical Record
        encounters_for_medical_record = get_encounters_by_medical_record_id(
            medical_record._id, return_raw=False
        )

        # - Create a `step-2` Attestation for the Medical Record.
        attestations_id = add_medical_record_attestation(
            attestation_type='final-review',
            encounter_ids=[encounter._id for encounter in encounters_for_medical_record],
            user_id=user_id, entity_id=medical_record._id,
            phase=phase
        )

        if attestations_id:
            attestation = get_attestation_by_id(attestations_id)
            attestations_ids.append(str(attestation._id))

    return attestations_ids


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


def create_missing_entity_attestation(
    user_id: str,
    entity_id: str,
    attestation_type: str,
    phase: str,
    comment: str,
    reason: str = None,
) -> str:
    """Create an Attestation for the given entity, attestation type, phase, comment and user"""
    from v2.medical_record_status.service import update_medical_record_status_by_id
    from workflow.models import workflow_id_from_workflow_collection
    valid_user_id = (
        user_id
        if is_valid_user_id(user_id, raise_exception=True)
        else None
    )

    attestation_id = None
    medical_record_id = entity_id
    if attestation_type == 'visit-recognition-validation-missing-encounter':
        attestation_id = missing_encounter(
            valid_user_id,
            entity_id,
            phase,
            comment
        )
    elif attestation_type == 'visit-recognition-validation-missing-label':
        from v2.encounter.service import get_encounter_by_id
        encounter = get_encounter_by_id(entity_id)
        medical_record_id = encounter.medical_record_id
        attestation_id = missing_label(
            valid_user_id,
            entity_id,
            phase,
            comment
        )
    elif attestation_type == 'final-review':
        attestation_id = final_review_escalation(
            valid_user_id,
            entity_id,
            phase,
            comment,
            reason
        )

    workflow_id = workflow_id_from_workflow_collection("Soft Reject")["_id"]
    update_medical_record_status_by_id(
        workflow_id,
        medical_record_id,
        valid_user_id
    )

    # update medical record state id
    update_medical_record_by_id(
        medical_record_id=medical_record_id,
        state_id=workflow_id,
    )  

    return attestation_id


def missing_encounter(
    valid_user_id: str,
    medical_record_id: str,
    phase: str,
    comment: str
) -> str:
    """Create an Attestation for the given entity, phase, comment and user"""
    from v2.medical_record.models import is_valid_medical_record_id

    valid_medical_record_id = (
        medical_record_id
        if is_valid_medical_record_id(medical_record_id, raise_exception=True)
        else None
    )

    attestation_id = add_missing_entity_attestation(
        attestation_type='visit-recognition-validation-missing-encounter',
        user_id=valid_user_id,
        entity_id=valid_medical_record_id,
        phase=phase,
        comment=comment
    )

    if attestation_id:
        attestation = get_attestation_by_id(attestation_id)
        return attestation._id


def missing_label(
    valid_user_id: str,
    encounter_id: str,
    phase: str,
    comment: str
) -> str:
    """Create an Attestation for the given entity, phase, comment and user"""
    from v2.encounter.service import get_encounter_by_id
    from workflow.models import workflow_id_from_workflow_collection
    from v2.encounter_status.service import add_or_update_encounter_status

    encounter = get_encounter_by_id(encounter_id)
    valid_encounter_id = encounter._id

    attestation_id = add_missing_entity_attestation(
        attestation_type='visit-recognition-validation-missing-label',
        user_id=valid_user_id,
        entity_id=valid_encounter_id,
        phase=phase,
        comment=comment
    )

    if attestation_id:
        attestation = get_attestation_by_id(attestation_id)
        workflow_id = workflow_id_from_workflow_collection("Soft Reject")["_id"]
        add_or_update_encounter_status(
            workflow_id,
            valid_encounter_id
        )
        return attestation._id


def final_review_escalation(
    valid_user_id: str,
    entity_id: str,
    phase: str,
    comment: str,
    reason: str,
) -> Attestation or dict:
    """Create Final Review Escalation"""
    from v2.medical_record.models import is_valid_medical_record_id

    valid_medical_record_id = (
        entity_id
        if is_valid_medical_record_id(entity_id, raise_exception=True)
        else None
    )

    attestation_id = add_missing_entity_attestation(
        attestation_type='visit-recognition-validation-missing-label',
        user_id=valid_user_id,
        entity_id=valid_medical_record_id,
        phase=phase,
        comment=comment,
        reason=reason,
    )

    if attestation_id:
        attestation = get_attestation_by_id(attestation_id)
        return attestation._id


def get_attestation_by_entity_id(
    entity_id: str,
    attestation_type: str,
    phase: str,
    return_raw: bool = False,
) -> Attestation or dict:
    """Check if Attestation already exist and return its Id

    Args:
        entity_id: Entity User is Attesting to
        attestation_type: Attestation type made
        phase: phase for attestation type
        return_raw: should return raw dict

    Returns:
        Attestation
    """
    attestation_raw = None

    # Get all attestation of softReject Type
    if attestation_type == SOFT_REJECT_TYPE:
        fr_step_two = 'final-review'
        # Get attestations for vr step one
        vr_step_one_type = 'visit-recognition-validation-missing-encounter'
        vr_step_one_attestation = get_attestation_dao_by_meta_data(
            entity_id,
            vr_step_one_type,
            'step-1'
        )

        # Get attestations for vr step two
        vr_step_two_type = 'visit-recognition-validation-missing-label'
        vr_step_two_attestation = get_attestation_dao_by_meta_data(
            entity_id,
            vr_step_two_type,
            'step-2'
        )

        # Get attestations for vr step one
        fr_type = 'final-review'
        fr_step_one_attestation = get_attestation_dao_by_meta_data(
            entity_id,
            fr_type,
            'step-1'
        )

        # Get attestations for vr step two
        fr_type = 'final-review'
        fr_step_two_attestation = get_attestation_dao_by_meta_data(
            entity_id,
            fr_type,
            'step-2'
        )

        # We only want the most recent attestation in the process.
        if fr_step_two_attestation:
            attestation_raw = fr_step_two_attestation
        elif fr_step_one_attestation:
            attestation_raw = fr_step_one_attestation
        elif vr_step_two_attestation:
            attestation_raw = vr_step_two_attestation
        elif vr_step_one_attestation:
            attestation_raw = vr_step_one_attestation
    else:
        attestation_raw = get_attestation_dao_by_meta_data(
            entity_id,
            attestation_type,
            phase
        )

    if not attestation_raw:
        raise EntityNotFound(
            f"Attestation with a "
            f"entity_id: {entity_id},"
            f"attestation_type: {attestation_type},"
            f"phase: {phase},"
            f" does not exist")

    attestation = generate_attestation(**attestation_raw)
    if return_raw:
        return asdict(attestation)

    return attestation


def delete_icd_label_attestation(
    entity_id: str,
    user_id: str,
    label: Label,
    reason: str,
    comment: str,
    return_raw: bool = False,
) -> Attestation or dict:
    """Create Deleted ICD Label Attestation

    Args:
        entity_id: Encounter id User is Attesting to
        user_id: User id for user making the action.
        reason: user select enum of reasons
        comment: user entered comment
        label: Label user is attesting to deleting
        return_raw: should return raw dict

    Returns:
        Attestation
    """
    from v2.encounter.service import get_encounter_by_id

    valid_encounter_id = (
        entity_id
        if get_encounter_by_id(entity_id, return_raw=True)
        else None
    )

    valid_user_id = (
        user_id
        if is_valid_user_id(user_id, raise_exception=True)
        else None
    )

    attestation_id = add_delete_icd_label_attestation(
        entity_id=valid_encounter_id,
        user_id=valid_user_id,
        labels=[asdict(label)],
        comment=comment,
        reason=reason,
    )

    if attestation_id:
        attestation = get_attestation_by_id(attestation_id, return_raw=return_raw)

        return attestation


def update_icd_label_attestation(
    entity_id: str,
    user_id: str,
    label: Label,
    return_raw: bool = False,
) -> Attestation or dict:
    """Create Update ICD Label Attestation

    Args:
        entity_id: Encounter id User is Attesting to
        user_id: User id for user making the action.
        label: Label user is attesting to deleting
        return_raw: should return raw dict

    Returns:
        Attestation
    """
    from v2.encounter.service import get_encounter_by_id

    valid_encounter_id = (
        entity_id
        if get_encounter_by_id(entity_id, return_raw=True)
        else None
    )

    valid_user_id = (
        user_id
        if is_valid_user_id(user_id, raise_exception=True)
        else None
    )

    attestation_id = add_update_icd_label_attestation(
        entity_id=valid_encounter_id,
        user_id=valid_user_id,
        labels=[asdict(label)],
    )

    if attestation_id:
        attestation = get_attestation_by_id(attestation_id, return_raw=return_raw)

        return attestation


def add_icd_label_attestation(
    entity_id: str,
    user_id: str,
    label: Label,
    return_raw: bool = False,
) -> Attestation or dict:
    """Create add ICD Label Attestation

    Args:
        entity_id: Encounter id User is Attesting to
        user_id: User id for user making the action.
        label: Label user is attesting to deleting
        return_raw: should return raw dict

    Returns:
        Attestation
    """
    from v2.encounter.service import get_encounter_by_id

    valid_encounter_id = (
        entity_id
        if get_encounter_by_id(entity_id, return_raw=True)
        else None
    )

    valid_user_id = (
        user_id
        if is_valid_user_id(user_id, raise_exception=True)
        else None
    )

    attestation_id = add_add_icd_label_attestation(
        entity_id=valid_encounter_id,
        user_id=valid_user_id,
        labels=[asdict(label)],
    )

    if attestation_id:
        attestation = get_attestation_by_id(attestation_id, return_raw=return_raw)

        return attestation


def create_validate_reject_report_attestation(medical_record_id: str, user_id: str) -> str:
    """
    Create a Reject Attestation for the user validating the Reject Report.

    Args:
        medical_record_id: MedicalRecord id for validated report.
        user_id: User Id for user making the attestation.

    Returns:
        Attestation id
    """
    attestation = {
        ENTITY_ID: medical_record_id,
        USER_ID: user_id,
        TYPE: REJECT_VALIDATION_TYPE,
    }

    attestation_id = create_attestation_dao(**attestation)

    return attestation_id


def create_reinstate_medical_record_attestation(
        medical_record_id: str,
        user_id: str,
        comment: str,
        assigned_to_id: str = None
) -> str:
    """
    Create a Reinstate Medical Record Attestation.

    Args:
        medical_record_id: MedicalRecord id for validated report.
        user_id: User Id for user making the attestation.
        comment: user entered comment.
        assigned_to_id: User id MedicalRecord is being assigned to.

    Returns:
        Attestation id
    """
    attestation = {
        ENTITY_ID: medical_record_id,
        USER_ID: user_id,
        ASSIGNED_TO_ID: assigned_to_id,
        TYPE: REINSTATE_TYPE,
        COMMENT: comment
    }

    attestation_id = create_attestation_dao(**attestation)

    return attestation_id
