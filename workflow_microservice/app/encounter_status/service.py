# -*- coding: utf-8 -*-
"""app.encounter_status.service.py

This module contains the business logic for EncounterStatus
"""
from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from typing import List, TypeVar, Type

from app.service import service_wrapper
from logger import BaseLogger
from app.errors import EntityNotFound
from app.encounter_status.models import (
    get_encounter_status_doa_by_encounter_id,
    update_encounter_status_dao, add_encounter_status, get_encounter_status_doa_by_id,
)

T = TypeVar('T')

logger = BaseLogger('Encounter Status Service')


@dataclass
class EncounterStateHistory:
    """StateHistoryDAO Object"""
    state: str
    time_stamp: datetime = field(default=None)


@dataclass
class EncounterStatus:
    """MedicalRecord Object"""
    _id: str
    encounter_id: str
    state_history: List[EncounterStateHistory]

    def add_state_history(self: Type[T], new_state_history: EncounterStateHistory) -> T:
        """Create a StateHistory object and add it to the MedicalRecordStatus"""
        state_history = self.state_history
        state_history.append(new_state_history)
        return self

    def get_current_state(self) -> EncounterStateHistory:
        """Get The current StateHistory object"""

        def reduce_by_time(
            state_history_1: EncounterStateHistory,
            state_history_2: EncounterStateHistory
        ) -> EncounterStateHistory:
            """

            Args:
                state_history_1: StateHistory compare time
                state_history_2: StateHistory compare time
            Returns:
                StateHistory
            """
            state_history_1_time = state_history_1.time_stamp
            state_history_2_time = state_history_2.time_stamp

            if state_history_1_time > state_history_2_time:
                return state_history_1

            return state_history_2

        current_state_history = sorted(self.state_history, key=lambda x: x.time_stamp)[-1]
        return current_state_history


def generate_encounter_state_history(
    state: str,
    time_stamp: datetime = None,
    **kwargs
) -> EncounterStateHistory:
    """Generate EncounterStateHistory object

    Args:
        state:  Workflow id
        time_stamp: Time stamp for when the state was created.

    Returns:
        EncounterStateHistory
    """
    if time_stamp is None:
        time_stamp = datetime.now(tz=timezone.utc)

    return EncounterStateHistory(
        state=str(state),
        time_stamp=time_stamp
    )


def generate_encounter_status(
    _id: str,
    encounter_id: str,
    state_history: List[dict],
    **kwargs,
) -> EncounterStatus:
    """Generate a State EncounterStatus

    Args:
        _id: data base id
        encounter_id: Encounter id
        state_history: list of StateHistoryDAO Objects

    Returns:
        MedicalRecordStatus
    """
    return EncounterStatus(
        _id=str(_id),
        encounter_id=str(encounter_id),
        state_history=[
            generate_encounter_state_history(**_state_history) for _state_history in state_history
        ],
    )


@service_wrapper(
    logger=logger,
    msg='Update Encounter Status by Medical Record Id',
    details=['workflow_id', 'medical_record_id']
)
def update_encounter_status_by_medical_record_id(
    workflow_id: str,
    medical_record_id: str,
) -> EncounterStatus:
    """Update encounter status for all encounter that belong to a given medical record

    Args:
        workflow_id: Workflow Id
        medical_record_id: Medical Record Id

    Returns:
        List EncounterStatus
    """
    from app.encounter.service import get_encounters_by_medical_record_id

    encounters = get_encounters_by_medical_record_id(medical_record_id)

    for encounter in encounters:
        add_or_update_encounter_status(
            workflow_id,
            encounter._id
        )


@service_wrapper(logger=logger, msg='Add or Update Encounter Status', details=['workflow_id', 'entity_id', 'service'])
def add_or_update_encounter_status(
    workflow_id: str,
    entity_id: str,
    service: str = None,
) -> dict:
    """Add or Update Encounter status

    Args:
        workflow_id: workflow status id
        entity_id: Encounter id
        service: vr if medical record is in vr else fr

    Returns:
        EncounterStatus
    """
    from app.workflow.models import validate_workflow_id
    from app.encounter.service import get_encounter_by_id
    from app.workflow.models import workflow_id_from_workflow_collection
    from app.reporting.service import delete_encounter_report_entry
    from app.reporting.service import create_encounter_patient_report_entry

    valid_work_flow_id = (
        str(workflow_id)
        if validate_workflow_id(workflow_id)
        else False
    )

    if not valid_work_flow_id:
        raise EntityNotFound(f"Workflow id:{workflow_id} does not exist")

    encounter = get_encounter_by_id(entity_id)

    encounter_status = get_encounter_status_by_encounter_id(
        encounter._id,
        raise_exception=False
    )

    new_state_history = generate_encounter_state_history(
        state=valid_work_flow_id,
    )

    # check if encounter_status exist and update it, else create one.
    if encounter_status:
        encounter_status.add_state_history(new_state_history)
        update_encounter_status(encounter_status)
    else:
        encounter_status = create_encounter_status(
            encounter_id=encounter._id,
            state_history=new_state_history
        )
    # TODO update methods to return str and not Object ids
    in_progress_workflow_id = str(workflow_id_from_workflow_collection("In Progress")["_id"])
    deleted_id = str(workflow_id_from_workflow_collection("Deleted")["_id"])
    complete_id = str(workflow_id_from_workflow_collection("Complete")["_id"])

    if valid_work_flow_id == deleted_id:
        delete_encounter_report_entry(encounter._id)
    elif valid_work_flow_id in in_progress_workflow_id and service != "vr":
        create_encounter_patient_report_entry(encounter._id)

    return asdict(encounter_status)


@service_wrapper(logger=logger, msg='Get Encounter Status by Id', details=['_id'])
def get_encounter_status_by_id(
    _id: str,
    return_raw: bool = False,
) -> EncounterStatus or dict:
    """Get EncounterStatus by status id

    Args:
        _id: EncounterStateHistory Id
        return_raw: should return raw data

    Returns:
        EncounterStatus
    """
    raw_encounter_status = get_encounter_status_doa_by_id(
        _id
    )

    if not raw_encounter_status:
        raise EntityNotFound(f"EncounterStatus  with id:{_id} does not exist")

    if return_raw:
        return raw_encounter_status

    return generate_encounter_status(**raw_encounter_status)


@service_wrapper(logger=logger, msg='Get Encounter Status by Encounter Id', details=['encounter_id'])
def get_encounter_status_by_encounter_id(
    encounter_id: str,
    return_raw: bool = False,
    raise_exception: bool = True,
) -> EncounterStatus or dict:
    """Get current EncounterStatus by Encounter id.

    Args:
        encounter_id: Encounter Id
        return_raw: should return raw data
        raise_exception: raise exception if not found

    Returns:
        EncounterStatus
    """
    raw_encounter_status = get_encounter_status_doa_by_encounter_id(
        encounter_id
    )

    if raise_exception and not raw_encounter_status:
        raise EntityNotFound(f"EncounterStatus for Encounter with id:{encounter_id} does not exist")
    elif not raw_encounter_status:
        return None

    if return_raw:
        return raw_encounter_status

    return generate_encounter_status(**raw_encounter_status)


@service_wrapper(
    logger=logger,
    msg='Update Encounter Status by Encounter',
    details=['encounter_status.encounter_id', 'encounter_status._id']
)
def update_encounter_status(
    encounter_status: EncounterStatus
) -> EncounterStatus:
    """
    Update EncounterStatus

    Args:
        encounter_status:

    Returns:
        Updated MedicalRecord
    """
    raw_encounter_status = asdict(encounter_status)
    encounter_status_id = update_encounter_status_dao(
        **raw_encounter_status
    )

    if not encounter_status_id:
        logger.info(
            f"Encounter with Id:{encounter_status._id} was not updated!"
        )
        raise EntityNotFound(f"Encounter with Id:{encounter_status._id} was not updated!")

    return get_encounter_status_by_id(encounter_status._id)


@service_wrapper(logger=logger, msg='Create Encounter Status', details=['encounter_id'])
def create_encounter_status(
    encounter_id: str,
    state_history: EncounterStateHistory,
) -> EncounterStatus:
    """Create a EncounterStateHistory for given Encounter

    Args:
        encounter_id: Encounter id
        state_history: EncounterStateHistory

    Returns:
        EncounterStatus
    """
    raw_encounter_status = {
        "encounter_id": encounter_id,
        "state_history": [asdict(state_history)]
    }

    encounter_status_id = add_encounter_status(
        raw_encounter_status,
    )

    encounter_status = get_encounter_status_by_id(encounter_status_id)

    return encounter_status
