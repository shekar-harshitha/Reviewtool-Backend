# -*- coding: utf-8 -*-
"""app.medical_record_status.service.py

This module contains the business logic for MedicalRecords
"""
from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import List

from app.errors import EntityNotFound
from app.medical_record_status import medical_record_status_v2_logger
from app.medical_record_status.models import (
    add_medical_record_status,
    get_medical_record_status_doa_by_id,
    get_medical_record_status_doa_by_medical_record_id,
    get_current_medical_status,
    update_medical_record_status_dao,
)
from app.models import MONGO_ID


@dataclass
class StateHistory:
    """StateHistoryDAO Object"""
    state: str
    assignee: str or None = field(default=None)
    time_stamp: datetime = field(default=datetime.utcnow())


@dataclass
class MedicalRecordStatus:
    """MedicalRecord Object"""
    _id: str
    medical_record_id: str
    state_history: List[StateHistory]

    def add_state_history(self, new_state_history: StateHistory) -> List[StateHistory]:
        """Create a StateHistory object and add it to the MedicalRecordStatus"""
        self.state_history.insert(0, new_state_history)
        return self.state_history


def generate_state_history(
    state: str,
    assignee: str = None,
    time_stamp: datetime = None,
    **kwargs
) -> StateHistory:
    """Generate StateHistoryDAO object

    Args:
        state:  database id for workflow state
        assignee: database id for user work is assigned too.

    Returns:
        StateHistoryDAO
    """
    if time_stamp is None:
        time_stamp = datetime.utcnow()

    return StateHistory(
        state=str(state),
        assignee=str(assignee) if assignee else None,
        time_stamp=time_stamp
    )


def generate_medical_record_status(
    _id: str,
    medical_record_id: str,
    state_history: List[dict],
    **kwargs,
) -> MedicalRecordStatus:
    """Generate a State MedicalRecordStatus

    Args:
        _id: data base id
        medical_record_id: data base id for MEdical Record
        state_history: list of StateHistoryDAO Objects

    Returns:
        MedicalRecordStatus
    """
    return MedicalRecordStatus(
        _id=str(_id),
        medical_record_id=str(medical_record_id),
        state_history=[generate_state_history(**state_history) for state_history in state_history],
    )


def update_medical_record_status_by_id(
    work_flow_id: str,
    entity_id: str,
    user_id: str = None,
    reason: str = None,
) -> dict:
    """Update MedicalRecordStatus

    Args:
        work_flow_id: workflow status id
        entity_id: MedicalRecord id
        user_id: User
        reason: Reason for Reject status

    Returns:
        MedicalRecordStatus
    """
    from app.workflow.models import validate_workflow_id
    from app.medical_record.service import get_medical_record_by_id
    from app.workflow.models import workflow_id_from_workflow_collection
    from app.reporting.service import update_report_status_for_medical_record
    from app.encounter_status.service import update_encounter_status_by_medical_record_id

    valid_work_flow_id = (
        work_flow_id
        if validate_workflow_id(work_flow_id)
        else False
    )

    if not valid_work_flow_id:
        raise Exception(f"Workflow id:{work_flow_id} does not exist")

    # Validate MedicalRecord id down stream
    medical_record = get_medical_record_by_id(entity_id)

    current_status = get_medical_record_status_doa_by_medical_record_id(
        medical_record._id
    )

    medical_record_status = generate_medical_record_status(
        **get_medical_record_status_doa_by_medical_record_id(
            medical_record._id
        )
    )

    updated_state_history_entry = generate_state_history(
        valid_work_flow_id,
        user_id
    )

    # TODO update methods to return str and not Object ids
    rejected_workflow_id = str(workflow_id_from_workflow_collection("Rejected")["_id"])
    new_workflow_id = str(workflow_id_from_workflow_collection("New")["_id"])
    soft_reject_id = str(workflow_id_from_workflow_collection("Soft Reject")["_id"])
    reject_id = str(workflow_id_from_workflow_collection("Rejected")["_id"])
    deleted_id = str(workflow_id_from_workflow_collection("Deleted")["_id"])
    complete_id = str(workflow_id_from_workflow_collection("Complete")["_id"])
    vr_validation_complete_workflow_id = str(workflow_id_from_workflow_collection("VR Validation Complete")["_id"])
    waiting_for_vr_validation_id = str(workflow_id_from_workflow_collection("Waiting for VR Validation")["_id"])

    label_by_id = {
        rejected_workflow_id: "Rejected",
        soft_reject_id: "Soft Reject",
        complete_id: "Complete",
    }
    status_to_remove_assignee = {
        complete_id: "Complete",
        vr_validation_complete_workflow_id: "VR Validation Complete",
        soft_reject_id: "Soft Reject",
    }

    # update encounter status to new for VR complete or waiting for VR
    if valid_work_flow_id in [
            vr_validation_complete_workflow_id,
            waiting_for_vr_validation_id,
        ]:
        update_encounter_status_by_medical_record_id(
            new_workflow_id,
            medical_record._id,
        )

    # On update to Reject status
    if valid_work_flow_id == reject_id:
        from app.reporting.service import reject_medical_record
        # default reject reason
        reject_medical_record(medical_record._id, reason)

    # update report status
    if valid_work_flow_id in label_by_id:
        vr_output_ids, icd_output_ids = update_report_status_for_medical_record(
            medical_record._id,
            label_by_id[valid_work_flow_id]
        )

    # Remove assignee prior to updating medical record
    if valid_work_flow_id in status_to_remove_assignee:
        updated_state_history_entry.assignee = None

    # add new state history object to medical record status history.
    medical_record_status.add_state_history(
        updated_state_history_entry
    )

    updated_medical_record_status = update_medical_record_status(medical_record_status)
    return asdict(updated_medical_record_status)


def update_medical_record_status(
    medical_record_status: MedicalRecordStatus
) -> MedicalRecordStatus:
    """Update MedicalRecordStatus

    Returns:
        Updated MedicalRecord
    """
    raw_medical_record_status = asdict(medical_record_status)
    medical_record_status_id = update_medical_record_status_dao(
        raw_medical_record_status
    )

    if medical_record_status_id:
        from app.medical_record.service import update_fields_on_medical_record
        update_fields_on_medical_record(
            medical_record_status.medical_record_id,
            medical_record_status.state_history[0]
        )
        return get_medical_record_status_by_id(medical_record_status_id)

    raise Exception(f"MedicalRecordStatus Id:{medical_record_status_id} was not updated")


def create_medical_record_status(
    medical_record_id: str,
) -> MedicalRecordStatus:
    """Create a MedicalRecordStatus for given MedicalRecord id with a status of "New"

    Args:
        medical_record_id: MedicalRecord Database id

    Returns:
        MedicalRecordStatus
    """
    from app.workflow.models import workflow_id_from_workflow_collection
    from app.medical_record.service import get_medical_record_by_id

    medical_record = get_medical_record_by_id(medical_record_id)
    new_status_id = workflow_id_from_workflow_collection("New")[MONGO_ID]
    state_history_raw = [asdict(generate_state_history(new_status_id))]

    medical_record_status_id = add_medical_record_status(
        medical_record._id,
        state_history_raw,
    )

    if medical_record_status_id:
        medical_record_status = get_medical_record_status_by_id(
            medical_record_status_id,
            return_raw=True
        )

        return medical_record_status

    raise Exception(f'unable to find medical_record_id with id:{medical_record_id} after creation')


def get_medical_record_status_by_id(
    medical_record_status_id: str,
    return_raw: bool = False
) -> MedicalRecordStatus or dict:
    """Get MedicalRecordStatus DAO by MedicalRecordStatus id.

    Args:
        medical_record_status_id: MedicalRecordStatus database id
        return_raw: should be returned as raw MedicalRecordStatus

    Returns:
        MedicalRecordStatus
    """
    medical_record_status_raw = get_medical_record_status_doa_by_id(medical_record_status_id)
    if not medical_record_status_raw:
        raise Exception(f"MedicalRecordStatus id:{medical_record_status_id} does not exist")

    medical_record_status = generate_medical_record_status(**medical_record_status_raw)
    if return_raw:
        return asdict(medical_record_status)

    return medical_record_status


def get_current_medical_record_status_by_medical_record_id(
    medical_record_id: str,
    return_raw: bool = False,
    raise_exception: bool = True,
) -> MedicalRecordStatus or dict or None:
    """Get current MedicalRecordStatus by MedicalRecord id.

    Args:
        medical_record_id: MedicalRecordId
        return_raw: should return raw MedicalRecordStatus
        raise_exception: should raise exception if status is not found

    Returns:
        MedicalRecordStatus or None
    """

    raw_medical_record_status_list = get_medical_record_status_doa_by_medical_record_id(
        medical_record_id
    )

    if raise_exception and not raw_medical_record_status_list:
        raise EntityNotFound(
            f"MedicalRecordStatus for MedicalRecord with id:{medical_record_id} does not exist"
        )
    elif not raw_medical_record_status_list:
        medical_record_status_v2_logger.warning(
            f"MedicalRecordStatus for MedicalRecord with id:{medical_record_id} does not exist"
        )
        return None

    raw_medical_record_status = get_current_medical_status(
        raw_medical_record_status_list
    )

    medical_records_current_state_history = generate_state_history(
        **raw_medical_record_status
    )

    if return_raw:
        return asdict(medical_records_current_state_history)

    return medical_records_current_state_history


def get_medical_record_state_history_by_medical_record_id(
        medical_record_id: str,
) -> MedicalRecordStatus:
    """
    Get MedicalRecords state history.
    Args:
        medical_record_id: MedicalRecord id

    Returns:
        MedicalRecordStatus
    """
    raw_medical_record_status_list = get_medical_record_status_doa_by_medical_record_id(
        medical_record_id
    )

    return generate_medical_record_status(**raw_medical_record_status_list)
