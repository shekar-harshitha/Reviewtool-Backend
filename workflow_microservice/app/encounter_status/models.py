# -*- coding: utf-8 -*-
"""app.encounter_status.models.py

This module perform data CRUD base operations for the encounter_status collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import field, dataclass, asdict
from datetime import datetime, timezone
from functools import reduce
from typing import List
from bson.objectid import ObjectId

from manage import microservice_db as db
from app.models import MONGO_ID, DAOAbstract
from app.encounter_status import encounter_status_v2_logger
from app.encounter_status.constants import (
    ENCOUNTER_STATUS_COLLECTION,
    ENCOUNTER_ID,
)


@dataclass
class EncounterStateHistoryDAO:
    """StateHistoryDAO Object"""
    state: ObjectId
    time_stamp: datetime = field(default=None)


@dataclass
class EncounterStatusDAO(DAOAbstract):
    """MedicalRecord Object"""
    encounter_id: ObjectId
    state_history: List[EncounterStateHistoryDAO]
    _id: ObjectId = field(default=-1)


def generate_encounter_state_history_dao(
        state: str or ObjectId,
        time_stamp: datetime = None,
        **kwargs
) -> EncounterStateHistoryDAO:
    """Generate EncounterStateHistoryDAO object

    Args:
        state:  database id for workflow state
        time_stamp: time_stamp for when state history was created

    Returns:
        StateHistoryDAO
    """
    if time_stamp is None:
        time_stamp = datetime.now(tz=timezone.utc)

    return EncounterStateHistoryDAO(
        state=ObjectId(state),
        time_stamp=time_stamp
    )


def generate_encounter_status_dao(
        encounter_id: str,
        state_history: List[dict],
        _id: str or ObjectId = None,
        **kwargs,
) -> EncounterStatusDAO:
    """Generate a State MedicalRecordStatusDAO

    Args:
        _id: EncounterStatusDAO id
        encounter_id: data base id for an Encounter
        state_history: list of StateHistoryDAO Objects

    Returns:
        MedicalRecordStatusDAO
    """
    return EncounterStatusDAO(
        _id=ObjectId(_id) if _id else -1,
        encounter_id=ObjectId(encounter_id),
        state_history=[
            generate_encounter_state_history_dao(**_state_history)
            for _state_history in state_history
        ],
    )


def get_current_encounter_status(raw_encounter_status: dict) -> dict:
    """Get the most recent StateHistory object from a EncounterStatusDAO.

    Args:
        raw_encounter_status: EncounterStatusDAO

    Returns:
        EncounterStatusDAO
    """

    def filter_by_time(
            state_history_1: EncounterStateHistoryDAO,
            state_history_2: EncounterStateHistoryDAO
    ) -> EncounterStateHistoryDAO:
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

    encounter_status_dao = generate_encounter_status_dao(
        **raw_encounter_status
    )

    encounter_state_history_list = encounter_status_dao.state_history

    current_state_history = filter(
        filter_by_time,
        encounter_state_history_list
    )

    # remove old state history object
    encounter_status_dao = asdict(encounter_status_dao)
    del encounter_status_dao['state_history']
    encounter_status_dao['state_history'] = [current_state_history]

    return encounter_status_dao


def get_encounter_status_doa_by_id(_id: str) -> dict or None:
    """Get EncounterStatusDAO from the encounterStatus collection by id.

    Args:
        _id: Encounter id

    Returns:
        EncounterStatusDAO as dict
    """
    try:
        encounter_status_object_id = ObjectId(_id)
        _filter = {MONGO_ID: encounter_status_object_id}
        raw_encounter_status = db[
            ENCOUNTER_STATUS_COLLECTION
        ].find_one(_filter)
        if raw_encounter_status:
            return asdict(generate_encounter_status_dao(**raw_encounter_status))

        return None
    except Exception as error:
        encounter_status_v2_logger.exception(error)


def get_encounter_status_doa_by_encounter_id(
        encounter_id: str
) -> dict or None:
    """ Get EncounterStatusDAO from the encounterStatus collection by Encounter id.

    Args:
        encounter_id: MedicalRecord id

    Returns:
        EncounterStatusDAO as dict
    """
    try:
        encounter_status_object_id = ObjectId(encounter_id)
        _filter = {ENCOUNTER_ID: encounter_status_object_id}
        raw_encounter_status = db[
            ENCOUNTER_STATUS_COLLECTION
        ].find_one(_filter)

        if raw_encounter_status:
            return asdict(
                generate_encounter_status_dao(
                    **{
                        **raw_encounter_status,
                        "state_history": sorted(
                            raw_encounter_status["state_history"], key=lambda x: x["time_stamp"])
                    }
                )
            )

        return None
    except Exception as error:
        encounter_status_v2_logger.exception(error)


def update_encounter_status_dao(
        _id: str,
        encounter_id: str,
        state_history: list,
) -> str or None:
    """
    Update the status object for an Encounter.

    Args:
        _id:
        encounter_id:
        state_history:

    Returns:
        EncounterStatusDAO as dict
    """
    try:
        encounter_dao = generate_encounter_status_dao(
            _id=_id,
            encounter_id=encounter_id,
            state_history=state_history
        )
        db_filter = {MONGO_ID: ObjectId(_id)}
        raw_encounter_status = db[
            ENCOUNTER_STATUS_COLLECTION
        ].update_one(
            db_filter,
            {
                "$set": encounter_dao.as_dao_dic()
            }
        )
        if raw_encounter_status.modified_count > 0:
            return encounter_dao.__getattribute__(MONGO_ID)

        encounter_status_v2_logger.warning(f"{raw_encounter_status}")
        return None
    except Exception as error:
        encounter_status_v2_logger.exception(error)
        raise Exception


def add_encounter_status(
        encounter_status: dict,
) -> str:
    """Add EncounterStatusDAO to the encounter status collection

    Args:
        encounter_status: state history

    Returns:
        EncounterStatusDAO id
    """
    try:
        encounter_status = generate_encounter_status_dao(
            **encounter_status
        )
        raw_batch = encounter_status.as_dao_dic()
        raw_encounter = db[ENCOUNTER_STATUS_COLLECTION].insert_one(raw_batch)
        return str(raw_encounter.inserted_id)
    except Exception as error:
        encounter_status_v2_logger.exception(error)
        raise Exception(error)
