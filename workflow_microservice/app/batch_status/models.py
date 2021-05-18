# -*- coding: utf-8 -*-
"""app.batch_status.models.py

This module perform data CRUD base operations for the batch_status collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import field, dataclass, asdict
from datetime import datetime, timezone
from functools import reduce
from typing import List
from bson.objectid import ObjectId

from manage import microservice_db as db
from app.models import MONGO_ID, DAOAbstract
from app.batch_status import batch_status_v2_logger
from app.batch_status.constants import (
    BATCH_STATUS_COLLECTION,
    BATCH_ID,
)


@dataclass
class BatchStateHistoryDAO:
    """BatchStateHistoryDAO Object"""
    state: ObjectId
    time_stamp: datetime = field(default=None)


@dataclass
class BatchStatusDAO(DAOAbstract):
    """BatchStatusDAO Object"""
    batch_id: ObjectId
    state_history: List[BatchStateHistoryDAO]
    _id: ObjectId = field(default=-1)


def generate_batch_state_history_dao(
    state: str or ObjectId,
    time_stamp: datetime = None,
    **kwargs
) -> BatchStateHistoryDAO:
    """Generate BatchStateHistoryDAO object

    Args:
        state:  database id for workflow state
        time_stamp: time_stamp for when state history was created

    Returns:
        BatchStateHistoryDAO
    """
    if time_stamp is None:
        time_stamp = datetime.now(tz=timezone.utc)

    return BatchStateHistoryDAO(
        state=ObjectId(state),
        time_stamp=time_stamp
    )


def generate_batch_status_dao(
    batch_id: str,
    state_history: List[dict],
    _id: str or ObjectId = None,
    **kwargs,
) -> BatchStatusDAO:
    """Generate a BatchStatusDAO

    Args:
        _id: BatchStatusDAO id
        batch_id: data base id for an Batch
        state_history: list of BatchStateHistoryDAO Objects

    Returns:
        BatchStatusDAO
    """
    return BatchStatusDAO(
        _id=ObjectId(_id) if _id else -1,
        batch_id=ObjectId(batch_id),
        state_history=[
            generate_batch_state_history_dao(**_state_history)
            for _state_history in state_history
        ],
    )


def get_current_batch_status(raw_batch_status: dict) -> dict:
    """Get the most recent BatchStateHistory object from a BatchStatusDAO.

    Args:
        raw_batch_status: raw BatchStatusDAO

    Returns:
        raw BatchStatusDAO
    """
    def reduce_by_time(
        state_history_1: BatchStateHistoryDAO,
        state_history_2: BatchStateHistoryDAO
    ) -> BatchStateHistoryDAO:
        """

        Args:
            state_history_1: BatchStateHistoryDAO
            state_history_2: BatchStateHistoryDAO
        Returns:
            BatchStateHistoryDAO
        """
        state_history_1_time = state_history_1.time_stamp
        state_history_2_time = state_history_2.time_stamp

        if state_history_1_time > state_history_2_time:
            return state_history_1

        return state_history_2

    batch_status_dao = generate_batch_status_dao(
        **raw_batch_status
    )

    batch_state_history_list = batch_status_dao.state_history

    current_state_history = reduce(
        reduce_by_time,
        batch_state_history_list
    )

    # remove old state history object
    batch_status_dao = asdict(batch_status_dao)
    del batch_status_dao['state_history']
    batch_status_dao['state_history'] = [asdict(current_state_history)]

    return batch_status_dao


def get_batch_status_doa_by_id(_id: str) -> dict or None:
    """Get BatchStatusDAO from the batchStatus collection by id.

    Args:
        _id: Batch id

    Returns:
        BatchStatusDAO as dict
    """
    try:
        batch_status_object_id = ObjectId(_id)
        _filter = {MONGO_ID: batch_status_object_id}
        raw_batch_status = db[
            BATCH_STATUS_COLLECTION
        ].find_one(_filter)
        if raw_batch_status:
            return asdict(generate_batch_status_dao(**raw_batch_status))

        return None
    except Exception as error:
        batch_status_v2_logger.exception(error)


def get_batch_status_doa_by_batch_id(
    batch_id: str
) -> dict or None:
    """ Get BatchStatusDAO from the batchStatus collection by Batch id.

    Args:
        batch_id: MedicalRecord id

    Returns:
        BatchStatusDAO as dict
    """
    try:
        batch_status_object_id = ObjectId(batch_id)
        _filter = {BATCH_ID: batch_status_object_id}
        raw_batch_status = db[
            BATCH_STATUS_COLLECTION
        ].find_one(_filter)

        if raw_batch_status:
            return get_current_batch_status(raw_batch_status)

        return None
    except Exception as error:
        batch_status_v2_logger.exception(error)


def get_batch_statuses_dao_by_workflow_id(
    workflow_id: str or ObjectId
) -> list or None:
    """ Get BatchStatusDAOs from the batchStatus collection by Workflow id.

    Args:
        workflow_id: Workflow id

    Returns:
        list
    """
    try:
        workflow_id = ObjectId(workflow_id)
        _filter = {'state_history.0.state': workflow_id}
        raw_batch_status = db[
            BATCH_STATUS_COLLECTION
        ].find(_filter)
        return list(raw_batch_status)
    except Exception as error:
        batch_status_v2_logger.exception(error)


def update_batch_status_dao(
    _id: str,
    batch_id: str,
    state_history: list,
) -> str or None:
    """
    Update the status object for an Batch.

    Args:
        _id:
        batch_id:
        state_history:

    Returns:
        BatchStatusDAO as dict
    """
    try:
        batch_dao = generate_batch_status_dao(
            _id=_id,
            batch_id=batch_id,
            state_history=state_history
        )
        db_filter = {MONGO_ID: ObjectId(_id)}
        raw_batch_status = db[
            BATCH_STATUS_COLLECTION
        ].update_one(
            db_filter,
            {
                "$set": batch_dao.as_dao_dic()
            }
        )
        if raw_batch_status.modified_count > 0:
            return batch_dao.__getattribute__(MONGO_ID)

        batch_status_v2_logger.warning(f"{raw_batch_status}")
        return None
    except Exception as error:
        batch_status_v2_logger.exception(error)
        raise Exception


def add_batch_status(
    batch_status: dict,
) -> str:
    """Add BatchStatusDAO to the batch status collection

    Args:
        batch_status: state history

    Returns:
        BatchStatusDAO id
    """
    try:
        batch_status = generate_batch_status_dao(
            **batch_status
        )
        raw_batch = batch_status.as_dao_dic()
        raw_batch = db[BATCH_STATUS_COLLECTION].insert_one(raw_batch)
        return str(raw_batch.inserted_id)
    except Exception as error:
        batch_status_v2_logger.exception(error)
        raise Exception(error)
