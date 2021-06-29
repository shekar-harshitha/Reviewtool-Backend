# -*- coding: utf-8 -*-
"""app.attestation.service.py

This module contains the business logic for Attestation
"""
from datetime import datetime, timezone

from app.service import service_wrapper
from logger import BaseLogger
from dataclasses import dataclass, asdict, field
from typing import List

from app.authentication.models import is_valid_user_id
from app.attestation.constants import (
    ENTITY_ID,
    USER_ID,
    TYPE,
    REJECT_VALIDATION_TYPE,
    REINSTATE_TYPE,
    ASSIGNED_TO_ID,
    COMMENT, SOFT_REJECT_TYPE, SoftRejectReasons,
)
from app.attestation.models import (
    add_encounter_attestation,
    get_attestation_dao_by_id,
    get_attestation_dao_by_meta_data,
    add_attestation,
    add_medical_record_attestation,
    add_delete_icd_label_attestation,
    add_update_icd_label_attestation, add_add_icd_label_attestation, create_attestation_dao,
)
from app.encounter_status.service import add_or_update_encounter_status
from app.errors import EntityNotFound
from app.label.service import Label
from app.medical_record.service import (
    update_medical_record_by_id, start_icd_extraction
)
from constants import MONGO_ID
from app.reporting.service import delete_medical_record_report_entries
from app.workflow.constants import WorkflowLabels

logger = BaseLogger('Attestation Service')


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
    details: dict = None
    assigned_to: str = field(default=None)
    time_stamp: datetime = None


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
    details: dict = None,
    time_stamp: datetime = None,
    **kwargs
) -> Attestation:
    """Generate Attestation"""
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)
    return Attestation(
        user_id=user_id,
        phase=phase,
        entity_id=entity_id,
        type=type,
        labels=[Label(**label) for label in labels],
        encounter_ids=[str(encounter_id) for encounter_id in encounter_ids],
        comment=comment,
        reason=reason,
        details=details,
        _id=_id,
        time_stamp=time_stamp,
        **kwargs
    )


@service_wrapper(
    logger=logger,
    msg='Update Medical Record Status by Workflow Status',
    details=['status', 'entity_id', 'valid_user_id'],
    throw=False
)
def update_medical_record_status_by_workflow_status(status: str, entity_id: str, valid_user_id):
    '''Update medical record status by workflow status'''
    from app.workflow.models import workflow_id_from_workflow_collection
    from app.medical_record_status.service import update_medical_record_status_by_id
    workflow_status_id = str(workflow_id_from_workflow_collection(status)["_id"])
    update_medical_record_status_by_id(
        workflow_status_id,
        entity_id,
        valid_user_id
    )
    # update medical record state id
    update_medical_record_by_id(
        medical_record_id=entity_id,
        state_id=workflow_status_id,
    )


@service_wrapper(
    logger=logger,
    msg='Create Attestation',
    details=['user_id', 'entity_id', 'attestation_type', 'phase']
)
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
    encounters = None
    if attestation_type == 'visit-recognition-validation':
        attestation_ids, encounters = create_visit_recognition_validation_attestation(
            valid_user_id, entity_id, phase)
        if phase == "step-3":
            status = "VR Validation Complete"
    else:
        attestation_ids = create_final_review_attestation(
            valid_user_id, entity_id, phase)
        if phase == "step-2":
            status = "Complete"

    if status:
        if status == "VR Validation Complete":
            # check valid encounters
            valid_encounters = [encounter for encounter in encounters if encounter.is_valid != 'no']
            # Start ICD extraction on entity_id {Medical Record Id} if no encounters complete MR
            if valid_encounters:
                icd_extraction_invoked = start_icd_extraction(entity_id, valid_encounters)
                update_medical_record_status_by_workflow_status(status, entity_id,
                                                                valid_user_id)
            else:
                logger.info(
                    f'ICD extraction for MedicalRecord id:{entity_id} was skiped due to no encounters found.')
                update_medical_record_status_by_workflow_status("Complete", entity_id,
                                                                valid_user_id)
        else:
            update_medical_record_status_by_workflow_status(status, entity_id, valid_user_id)

    return attestation_ids


@service_wrapper(
    logger=logger,
    msg='Create Visit Recognition Validation Attestation',
    details=['user_id', 'entity_id', 'phase']
)
def create_visit_recognition_validation_attestation(
    user_id: str,
    entity_id: str,
    phase: str,
) -> (List[str], List[dict]):
    """Create Attestation for VR Validation

    Args:
        user_id: User id
        entity_id: Entity User is Attesting too
        phase: Phase of VR Validation

    Returns:
        List of attestation ids, state to move
    """
    from app.encounter.service import (
        get_id_for_label_by_label_name,
        get_encounters_by_medical_record_id,
        get_encounter_by_id
    )
    from app.workflow.models import workflow_id_from_workflow_collection
    from app.label_position.service import (
        get_label_position, map_label_position_to_label, get_label_positions
    )

    attestations_ids = []
    encounters_for_medical_record = []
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
            encounter_start_lp = get_label_position(encounter_id=encounter._id, label_id=encounter_start_id)
            encounter_end_lp = get_label_position(encounter_id=encounter._id, label_id=encounter_end_id)
            encounter_start_label = map_label_position_to_label(encounter_start_lp)
            encounter_end_label = map_label_position_to_label(encounter_end_lp)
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

        valid_vr_labels = get_label_positions(
            encounter_id=encounter._id,
            service='vr',
            is_valid='yes'
        )
        encounters_labels = [asdict(map_label_position_to_label(lp)) for lp in valid_vr_labels]

        attestations_id = add_encounter_attestation(
            attestation_type='visit-recognition-validation',
            user_id=user_id,
            entity_id=encounter._id,
            phase=phase,
            labels=encounters_labels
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
        from app.medical_record.service import get_medical_record_by_id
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

    return attestations_ids, encounters_for_medical_record


@service_wrapper(logger=logger, msg='Create Final Review Attestation', details=['user_id', 'entity_id', 'phase'])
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
    from app.workflow.models import workflow_id_from_workflow_collection
    from app.reporting.service import create_encounter_report_icd_entry
    from app.encounter.service import (
        get_encounters_by_medical_record_id,
        get_encounter_by_id
    )
    from app.label_position.service import map_label_position_to_label
    from app.label_position.service import get_label_positions

    attestations_ids = []
    if phase == 'step-1':
        # - Validate entity_id belongs to an Encounter
        encounter = get_encounter_by_id(entity_id)

        # - Create a `step-1` Attestation for the Encounter, attestation must include.
        #     all valid ICD Labels

        valid_icd_labels = get_label_positions(
            encounter_id=encounter._id,
            service='icd',
            is_valid='yes'
        )
        encounters_labels = [asdict(map_label_position_to_label(lp)) for lp in valid_icd_labels]

        attestations_id = add_encounter_attestation(
            attestation_type='final-review',
            user_id=user_id, entity_id=encounter._id,
            phase=phase, labels=encounters_labels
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
        from app.medical_record.service import get_medical_record_by_id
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


@service_wrapper(logger=logger, msg='Get Attestation By Id', details=['_id'])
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


@service_wrapper(
    logger=logger,
    msg='Create Soft Reject Attestion',
    details=['user_id', 'entity_id', 'phase', 'comment', 'reason']
)
def create_soft_reject_attestation(
    user_id: str,
    entity_id: str,
    phase: str,
    comment: str,
    reason: str = None,
) -> str:
    """Creates a soft reject attestation

    Args:
        user_id: user_id
        entity_id: Medical Record ID
        phase: phase
        comment: comment
        reason: reason

    Returns:
        attestation_id as string
    """
    from app.comments.service import save_comment
    from app.medical_record_status.service import update_medical_record_status_by_id
    from app.workflow.models import workflow_id_from_workflow_collection

    medical_record_id = entity_id

    # validate user_id
    is_valid_user_id(user_id, raise_exception=True)

    # get workflow
    attestation_type = SOFT_REJECT_TYPE
    if reason == SoftRejectReasons.ENCOUNTER_BOUNDARIES:
        workflow_label = WorkflowLabels.WAITING_FOR_VR_VALIDATION
    else:
        workflow_label = SOFT_REJECT_TYPE
    workflow_id = str(workflow_id_from_workflow_collection(workflow_label)['_id'])

    # update medical_record status
    update_medical_record_status_by_id(
        work_flow_id=workflow_id,
        entity_id=medical_record_id,
        user_id=user_id
    )

    # update comment for medical record
    update_medical_record_by_id(
        medical_record_id=medical_record_id,
        comment=comment,
        # if workflow label is soft reject assigned_id is none
        assigned_id=None if workflow_label == SOFT_REJECT_TYPE else user_id,
    )

    # call create attestation dao
    attestation_id = add_attestation(
        attestation_type=attestation_type,
        user_id=user_id,
        entity_id=medical_record_id,
        phase=phase,
        comment=comment,
        reason=reason
    )

    # add Soft Reject Comment for medical record
    # if reason is other use comment as mr comment
    mr_comment = comment if reason == SoftRejectReasons.OTHER else reason
    save_comment(
        medical_record_id=medical_record_id,
        user_id=user_id,
        comment=mr_comment,
        comment_type=attestation_type
    )

    # for encounter boundaries soft reject remove any VR and ICD reports
    if reason == SoftRejectReasons.ENCOUNTER_BOUNDARIES:
        delete_medical_record_report_entries(medical_record_id)

    return attestation_id


@service_wrapper(
    logger=logger,
    msg='Create OCR Failure Attestation',
    details=['medical_record_id', 'attestation_type', 'phase', 'user_id']
)
def create_ocr_failure_attestation(
        medical_record_id: str,
        attestation_type: str,
        phase: str,
        user_id: str = None,
        details: dict = None
) -> str:
    """Creates an OCR Failure Attestation

    Args:
        medical_record_id: Medical Record ID
        attestation_type: OCR Failure label
        phase: OCR Failure phase
        user_id: user_id
        details: details of OCR Failure (notably page number and reason)

    Returns:
        attestation_id as string
    """
    from app.comments.service import save_comment
    from app.encounter.service import get_encounters_by_medical_record_id

    # create attestation for OCR Failure
    encounters = get_encounters_by_medical_record_id(medical_record_id)
    encounter_ids = [e._id for e in encounters]
    attestation_id = add_medical_record_attestation(
        attestation_type=attestation_type,
        user_id=user_id,
        entity_id=medical_record_id,
        phase=phase,
        encounter_ids=encounter_ids,
        details=details
    )
    # create comment for OCR Failure
    save_comment(
        medical_record_id=medical_record_id,
        user_id=user_id,
        comment=phase,
        comment_type=attestation_type
    )
    return attestation_id


@service_wrapper(
    logger=logger,
    msg='Get Attestation by Entity Id',
    details=['entity_id', 'attestation_type', 'phase']
)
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
    # Get all attestation of softReject Type
    if attestation_type == SOFT_REJECT_TYPE:
        attestation_raw = get_attestation_dao_by_meta_data(
            entity_id,
            attestation_type,
        )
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


@service_wrapper(
    logger=logger,
    msg='Delete ICD Label Attestation',
    details=['entity_id', 'user_id', 'label', 'reason', 'comment', 'attestation_type']
)
def delete_icd_label_attestation(
    entity_id: str,
    user_id: str,
    label: Label,
    reason: str,
    comment: str,
    attestation_type: str = None,
    return_raw: bool = False,
) -> Attestation or dict:
    """Create Deleted ICD Label Attestation

    Args:
        entity_id: Encounter id User is Attesting to
        user_id: User id for user making the action.
        reason: user select enum of reasons
        comment: user entered comment
        label: Label user is attesting to deleting
        attestation_type: attestation type to save on dao
        return_raw: should return raw dict

    Returns:
        Attestation
    """
    from app.encounter.service import get_encounter_by_id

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
        attestation_type=attestation_type
    )

    if attestation_id:
        attestation = get_attestation_by_id(attestation_id, return_raw=return_raw)

        return attestation


@service_wrapper(
    logger=logger,
    msg='Update ICD Label Attestation',
    details=['entity_id', 'user_id', 'label']
)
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
    from app.encounter.service import get_encounter_by_id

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


@service_wrapper(
    logger=logger,
    msg='Add ICD Label Attestation',
    details=['entity_id', 'user_id', 'label']
)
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
    from app.encounter.service import get_encounter_by_id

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


@service_wrapper(
    logger=logger,
    msg='Create Validate Reject Report Attestation',
    details=['medical_record_id', 'user_id']
)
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


@service_wrapper(
    logger=logger,
    msg='Create Reinstate Medical Record Attestation',
    details=['medical_record_id', 'user_id', 'comment', 'assigned_to_id']
)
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
