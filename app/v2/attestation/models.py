# -*- coding: utf-8 -*-
"""v2.label.models.py

This module perform data CRUD base operations for the encounter collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, field, asdict
from typing import List
from bson.objectid import ObjectId

from manage import microservice_db as db
from v2.attestation import attestation_v2_logger
from v2.attestation.constants import ATTESTATION_COLLECTION
from v2.label.models import LabelDAO, generate_label
from v2.models import DAOAbstract, MONGO_ID


@dataclass
class AttestationDAO(DAOAbstract):
    """EncounterDAO Attestation Object"""
    labels: List[LabelDAO]
    user_id: ObjectId or str
    phase: str
    attestation_id: ObjectId or str
    type: str
    _id: str or ObjectId = field(default=-1)


def generate_attestation_dao(
    user_id: ObjectId or str,
    phase: str,
    labels: list,
    attestation_id: ObjectId or str,
    type: str,
    _id: str = -1,
    **kwargs
) -> AttestationDAO:
    """Generate AttestationDAO

    Args:
        user_id: User id
        type: `visit-recognition-validation` or `final-review`
        phase: `step-1`, `step-2`, `step-3`
        labels: List of raw Labels
        attestation_id: id for document we are creating attestation
        _id: defaults to -1 identifies a newly generated encounter

    Returns:
        PositionDAO

    """
    return AttestationDAO(
        user_id=ObjectId(user_id),
        phase=phase,
        labels=[generate_label(**label) for label in labels],
        attestation_id=ObjectId(attestation_id),
        type=type,
        _id=_id
    )


def add_encounter_attestation(
    attestation_type: str,
    user_id: str,
    encounter_id: str,
    step: str,
    labels: list,
) -> str:
    """Add Attestation to the attestation collection

    Args:
        attestation_type: `visit-recognition-validation` or `final-review`
        user_id: User id
        encounter_id: Encounter id
        step: phase
        labels: Labels user is attesting too

    Returns:
        objectId as string (hexadecimal)
    """
    try:
        attestation_dao = generate_attestation_dao(
            user_id=user_id,
            type=attestation_type,
            phase=step,
            labels=labels,
            attestation_id=encounter_id
        )
        raw_attestation = attestation_dao.as_dao_dic()
        attestation_entry = db[
            ATTESTATION_COLLECTION
        ].insert_one(raw_attestation)
        return str(attestation_entry.inserted_id)
    except Exception as error:
        attestation_v2_logger.exception(error)
        raise Exception(error)


def get_attestation_dao_by_id(_id: str) -> dict:
    """Get Attestation from Attestation collection by id

    Args:
        _id: Attestation id

    Returns:
        list of AttestationDAOs
    """
    try:
        attestation_object_id = ObjectId(_id)
        db_filter = {MONGO_ID: attestation_object_id}
        raw_attestation = db[
            ATTESTATION_COLLECTION
        ].find_one(db_filter)
        return asdict(generate_attestation_dao(**raw_attestation))
    except Exception as error:
        attestation_v2_logger.exception(error)
