# -*- coding: utf-8 -*-
"""app.batch_status.service.py

This module contains the business logic for BatchStatus
"""
from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from typing import List, TypeVar, Type

from app.service import service_wrapper
from logger import BaseLogger
from app.errors import EntityNotFound
from app.batch_status.models import (
    get_batch_status_doa_by_batch_id,
    update_batch_status_dao, add_batch_status, get_batch_status_doa_by_id, get_batch_statuses_dao_by_workflow_id,
)

logger = BaseLogger('Batch Status Service')

T = TypeVar('T')


@dataclass
class BatchStateHistory:
    """BatchStateHistory Object"""
    state: str
    time_stamp: datetime = field(default=None)


@dataclass
class BatchStatus:
    """BatchStatus Object"""
    _id: str
    batch_id: str
    state_history: List[BatchStateHistory]

    def add_state_history(self: Type[T], new_state_history: BatchStateHistory) -> T:
        """Create a BatchStateHistory object and add it to the BatchStatus"""
        self.state_history.insert(0, new_state_history)
        return self


def generate_batch_state_history(
    state: str,
    time_stamp: datetime = None,
    **kwargs
) -> BatchStateHistory:
    """Generate BatchStateHistory object

    Args:
        state:  Workflow id
        time_stamp: Time stamp for when the state was created.

    Returns:
        BatchStateHistory
    """
    if time_stamp is None:
        time_stamp = datetime.now(tz=timezone.utc)

    return BatchStateHistory(
        state=str(state),
        time_stamp=time_stamp
    )


def generate_batch_status(
    _id: str,
    batch_id: str,
    state_history: List[dict],
    **kwargs,
) -> BatchStatus:
    """Generate a State BatchStatus

    Args:
        _id: data base id
        batch_id: Batch id
        state_history: list of BatchStateHistoryDAO Objects

    Returns:
        BatchStatus
    """
    return BatchStatus(
        _id=str(_id),
        batch_id=str(batch_id),
        state_history=[
            generate_batch_state_history(**_state_history) for _state_history in state_history
        ],
    )


@service_wrapper(logger=logger, msg='Add or Update Batch Status', details=['workflow_id', 'entity_id'])
def add_or_update_batch_status(
    workflow_id: str,
    entity_id: str,
) -> dict:
    """Add or Update Batch status

    Args:
        workflow_id: workflow status id
        entity_id: Batch id

    Returns:
        BatchStatus
    """
    from app.workflow.models import validate_workflow_id
    from app.batch.service import get_batch_by_id

    valid_work_flow_id = (
        workflow_id
        if validate_workflow_id(workflow_id)
        else False
    )

    if not valid_work_flow_id:
        raise EntityNotFound(f"Workflow id:{workflow_id} does not exist")

    batch = get_batch_by_id(entity_id)

    batch_status = get_batch_status_by_batch_id(
        batch._id,
        raise_exception=False
    )

    new_state_history = generate_batch_state_history(
        state=valid_work_flow_id,
    )

    # check if batch_status exist and update it, else create one.
    if batch_status:
        batch_status.add_state_history(new_state_history)
        update_batch_status(batch_status)
    else:
        batch_status = create_batch_status(
            batch_id=batch._id,
            state_history=new_state_history
        )

    return asdict(batch_status)


@service_wrapper(logger=logger, msg='Get Batch Status By Id', details=['_id'])
def get_batch_status_by_id(
    _id: str,
    return_raw: bool = False,
) -> BatchStatus or dict:
    """Get BatchStatus by status id

    Args:
        _id: BatchStateHistory Id
        return_raw: should return raw data

    Returns:
        BatchStatus
    """
    raw_batch_status = get_batch_status_doa_by_id(
        _id
    )

    if not raw_batch_status:
        raise EntityNotFound(f"BatchStatus  with id:{_id} does not exist")

    if return_raw:
        return raw_batch_status

    return generate_batch_status(**raw_batch_status)


@service_wrapper(logger=logger, msg='Get Batch Status By Batch Id', details=['batch_id'])
def get_batch_status_by_batch_id(
    batch_id: str,
    return_raw: bool = False,
    raise_exception: bool = True,
) -> BatchStatus or dict:
    """Get current BatchStatus by Batch id.

    Args:
        batch_id: Batch Id
        return_raw: should return raw data
        raise_exception: raise exception if not found

    Returns:
        BatchStatus
    """
    raw_batch_status = get_batch_status_doa_by_batch_id(
        batch_id
    )

    if raise_exception and not raw_batch_status:
        raise EntityNotFound(f"BatchStatus for Batch with id:{batch_id} does not exist")
    elif not raw_batch_status:
        return None

    if return_raw:
        return raw_batch_status

    return generate_batch_status(**raw_batch_status)


@service_wrapper(logger=logger, msg='Get Batch Statuses By Workflow Id', details=['workflow_id'])
def get_batch_statuses_by_workflow_id(
    workflow_id: str,
    return_raw: bool = False,
) -> BatchStatus or dict:
    """Get current BatchStatus by Workflow id.

    Args:
        workflow_id: Workflow Id
        return_raw: should return raw data

    Returns:
        BatchStatus
    """
    raw_batch_statuses = get_batch_statuses_dao_by_workflow_id(workflow_id)
    if return_raw:
        return raw_batch_statuses
    else:
        return [generate_batch_status(**raw_batch_status) for raw_batch_status in raw_batch_statuses]


@service_wrapper(logger=logger, msg='Update Batch Status')
def update_batch_status(
    batch_status: BatchStatus
) -> BatchStatus:
    """
    Update BatchStatus

    Args:
        batch_status:

    Returns:
        Updated MedicalRecord
    """
    raw_batch_status = asdict(batch_status)
    batch_status_id = update_batch_status_dao(
        **raw_batch_status
    )

    if not batch_status_id:
        logger.info(f"Batch with Id:{batch_status._id} was not updated!")
        raise EntityNotFound(f"Batch with Id:{batch_status._id} was not updated!")

    return get_batch_status_by_id(batch_status._id)


@service_wrapper(logger=logger, msg='Create Batch Status', details=['batch_id'])
def create_batch_status(
    batch_id: str,
    state_history: BatchStateHistory,
) -> BatchStatus:
    """Create a BatchStateHistory for given Batch

    Args:
        batch_id: Batch id
        state_history: BatchStateHistory

    Returns:
        BatchStatus
    """
    raw_batch_status = {
        "batch_id": batch_id,
        "state_history": [asdict(state_history)]
    }

    batch_status_id = add_batch_status(
        raw_batch_status,
    )

    batch_status = get_batch_status_by_id(batch_status_id)

    return batch_status
