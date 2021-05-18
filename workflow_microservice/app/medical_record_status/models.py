# -*- coding: utf-8 -*-
"""app.medical_record_status.models.py

This module perform data CRUD base operations for the medical_record collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import field, dataclass, asdict
from datetime import datetime, timezone
from functools import reduce
from typing import List
from bson.objectid import ObjectId

from app.medical_record.constants import MEDICAL_RECORD_COLLECTION
from manage import microservice_db as db
from app.models import MONGO_ID, DAOAbstract
from app.medical_record_status import medical_record_status_v2_logger
from app.medical_record_status.constants import (
    MEDICAL_RECORD_STATUS_COLLECTION,
    MEDICAL_RECORD_ID,
)


@dataclass
class StateHistoryDAO:
    """StateHistoryDAO Object"""
    state: ObjectId
    assignee: ObjectId = field(default=None)
    time_stamp: datetime = field(default=None)


@dataclass
class MedicalRecordStatusDAO(DAOAbstract):
    """MedicalRecord Object"""
    medical_record_id: ObjectId
    state_history: List[StateHistoryDAO]
    _id: ObjectId = field(default=-1)


def generate_state_history_dao(
        state: str or ObjectId,
        assignee: str or ObjectId = None,
        time_stamp: datetime = None,
        **kwargs
) -> StateHistoryDAO:
    """Generate StateHistoryDAO object

    Args:
        state:  database id for workflow state
        assignee: database id for user work is assigned too.
        time_stamp: time_stamp for when state history was created

    Returns:
        StateHistoryDAO
    """
    if time_stamp is None:
        time_stamp = datetime.now(tz=timezone.utc)

    return StateHistoryDAO(
        state=ObjectId(state),
        assignee=ObjectId(assignee) if assignee else None,
        time_stamp=time_stamp
    )


def generate_medical_record_status_dao(
        medical_record_id: str,
        state_history: List[dict],
        _id: str or ObjectId = None,
        **kwargs,
) -> MedicalRecordStatusDAO:
    """Generate a State MedicalRecordStatusDAO

    Args:
        _id: data base id
        medical_record_id: data base id for Medical Record
        state_history: list of StateHistoryDAO Objects

    Returns:
        MedicalRecordStatusDAO
    """
    return MedicalRecordStatusDAO(
        _id=ObjectId(_id) if _id else -1,
        medical_record_id=ObjectId(medical_record_id),
        state_history=[
            generate_state_history_dao(**state_history) for state_history in state_history
        ],
    )


def add_medical_record_status(
        medical_record_id: str,
        state_history: list,
) -> str:
    """Add MedicalRecordStatusDAO to the patientRecordStatus collection

    Args:
        medical_record_id: MedicalRecord database id
        state_history: state history of new

    Returns:
        MedicalRecordStatusDAO id
    """
    try:
        medical_record_dao = generate_medical_record_status_dao(
            medical_record_id=medical_record_id,
            state_history=state_history,
        )
        raw_batch = medical_record_dao.as_dao_dic()
        batch_entry = db[MEDICAL_RECORD_STATUS_COLLECTION].insert_one(raw_batch)
        return str(batch_entry.inserted_id)
    except Exception as error:
        medical_record_status_v2_logger.exception(error)
        raise Exception(error)


def get_medical_record_status_doa_by_id(_id: str) -> dict:
    """Get MedicalRecordStatusDAO from the patientRecordStatus collection by id.

    Args:
        _id: MedicalRecord id

    Returns:
        MedicalRecord as dict
    """
    try:
        medical_record_status_object_id = ObjectId(_id)
        _filter = {MONGO_ID: medical_record_status_object_id}
        medical_record_status_raw = db[
            MEDICAL_RECORD_STATUS_COLLECTION
        ].find_one(_filter)
        return asdict(generate_medical_record_status_dao(**medical_record_status_raw))
    except Exception as error:
        medical_record_status_v2_logger.exception(error)


def update_medical_record_dao(medical_record_status_dao_raw: dict) -> str or None:
    """Update MedicalRecordStatusDAO document in the patientRecordStatus collection

    Args:
        medical_record_status_dao_raw: dict representation of a MedicalRecord

    Returns:
        updated MedicalRecordStatus id
    """
    try:
        medical_record_status_dao = generate_medical_record_status_dao(
            **medical_record_status_dao_raw
        )
        db_filter = {MONGO_ID: medical_record_status_dao.__getattribute__(MONGO_ID)}
        raw_encounters = db[MEDICAL_RECORD_STATUS_COLLECTION].update_one(
            db_filter,
            {
                "$set": medical_record_status_dao.as_dao_dic()
            }
        )
        if raw_encounters.modified_count > 0:
            return medical_record_status_dao.__getattribute__(MONGO_ID)

        return None
    except Exception as error:
        medical_record_status_v2_logger.exception(error)
        raise Exception(error)


def get_medical_record_status_doa_by_medical_record_id(
        medical_record_id: str
) -> dict or None:
    """ Get MedicalRecordStatusDAO from the patientRecordStatus collection by MedicalRecord id.

    Args:
        medical_record_id: MedicalRecord id

    Returns:
        MedicalRecordStatusDAO as dict
    """
    try:
        medical_record_status_object_id = ObjectId(medical_record_id)
        _filter = {MEDICAL_RECORD_ID: medical_record_status_object_id}
        raw_medical_record_status = db[
            MEDICAL_RECORD_STATUS_COLLECTION
        ].find_one(_filter)

        if raw_medical_record_status is not None:
            return asdict(
                generate_medical_record_status_dao(**raw_medical_record_status)
            )

        return None
    except Exception as error:
        medical_record_status_v2_logger.exception(error)


def get_state_history_of_medical_record_dao(
        medical_record_id: str
) -> list or None:
    """ Get MedicalRecordStatusDAO from the patientRecordStatus collection by MedicalRecord id.

    Args:
        medical_record_id: MedicalRecord id

    Returns:
        MedicalRecordStatusDAO as dict
    """
    try:
        medical_record_status_object_id = ObjectId(medical_record_id)
        pipeline = [
            {'$match': {MEDICAL_RECORD_ID: medical_record_status_object_id}},
            {'$unwind': '$state_history'},
            {'$project': {
                'assignee': '$state_history.assignee',
                'time_stamp': '$state_history.time_stamp',
                'state': '$state_history.state',
            }},
            {'$lookup': {
                'from': 'users',
                'localField': 'assignee',
                'foreignField': MONGO_ID,
                'as': 'users'
            }},
            {'$unwind': {
                'path': '$users',
                'preserveNullAndEmptyArrays': True,
            }},
            {'$lookup': {
                'from': 'workflows',
                'localField': 'state',
                'foreignField': MONGO_ID,
                'as': 'workflows'
            }},
            {'$unwind': '$workflows'},
            {'$project': {
                'assignee': '$users.username',
                'time_stamp': '$time_stamp',
                'state': '$workflows.label',
            }},
        ]
        histories = db[MEDICAL_RECORD_STATUS_COLLECTION].aggregate(pipeline=pipeline)
        return list(histories)
    except Exception as error:
        medical_record_status_v2_logger.exception(error)


def get_current_medical_status(raw_medical_record_status: dict) -> dict:
    """Get the most recent StateHistory object from a MedicalRecordStatusDAO.

    Args:
        raw_medical_record_status: MedicalRecordStatusDAO

    Returns:
        MedicalRecordStatusDAO as dict
    """

    def reduce_by_time(
            state_history_1: StateHistoryDAO,
            state_history_2: StateHistoryDAO
    ) -> StateHistoryDAO:
        """

        Args:
            state_history_1:  StateHistoryDAO compare time
            state_history_2
        Returns:
            StateHistoryDAO
        """
        state_history_1_time = state_history_1.time_stamp
        state_history_2_time = state_history_2.time_stamp

        if state_history_1_time > state_history_2_time:
            return state_history_1

        return state_history_2

    medical_record_status_dao = generate_medical_record_status_dao(
        **raw_medical_record_status
    )

    medical_record_state_history_list = medical_record_status_dao.state_history

    current_state_history = reduce(
        reduce_by_time,
        medical_record_state_history_list
    )
    return asdict(current_state_history)


def update_medical_record_status_dao(raw_medical_record_status: dict) -> str or None:
    """Get the most recent StateHistory object from a MedicalRecordStatusDAO.

    Args:
        raw_medical_record_status: MedicalRecordStatusDAO

    Returns:
        MedicalRecordStatusDAO as dict
    """
    try:
        medical_record_status_dao = generate_medical_record_status_dao(**raw_medical_record_status)
        db_filter = {MONGO_ID: medical_record_status_dao._id}
        raw_encounters = db[
            MEDICAL_RECORD_STATUS_COLLECTION
        ].update_one(
            db_filter,
            {
                "$set": medical_record_status_dao.as_dao_dic()
            }
        )
        if raw_encounters.modified_count > 0:
            return medical_record_status_dao._id

        medical_record_status_v2_logger.warning(f"{raw_encounters}")
        return None
    except Exception as error:
        medical_record_status_v2_logger.exception(error)
        raise Exception


def get_workflow_status_of_records_assigned_to_user_dao(
        user_id: str,
) -> list:
    """
    Get list of workflow states for all Medical records assigned to given user id

    Args:
        user_id: User id

    Returns:
        list
    """
    pipeline = [
        {'$match': {'assigned_id': ObjectId(user_id)}},
        {'$group': {"_id": "$state_id"}}
    ]

    workflow_status_count = db[MEDICAL_RECORD_COLLECTION].aggregate(pipeline)

    return [str(status[MONGO_ID]) for status in workflow_status_count]


def get_workflow_status_of_records_in_a_batch_dao(
        batch_id: str,
) -> list:
    """
    Get list of workflow states for all Medical records assigned to given user id

    Args:
        batch_id: Batch id

    Returns:
        list
    """
    pipeline = [
        {'$match': {'batch_id': ObjectId(batch_id)}},
        {'$group': {"_id": "$state_id"}}
    ]

    workflow_status_count = db[MEDICAL_RECORD_COLLECTION].aggregate(pipeline)

    return [str(status[MONGO_ID]) for status in workflow_status_count]
