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
from v2.attestation.constants import ATTESTATION_COLLECTION, USER_ID, ENTITY_ID, PHASE, TYPE
from v2.label.models import LabelDAO, generate_label
from v2.models import DAOAbstract, MONGO_ID


@dataclass
class AttestationDAO(DAOAbstract):
    """EncounterDAO Attestation Object"""
    user_id: ObjectId or str
    phase: str
    entity_id: ObjectId or str
    type: str
    labels: List[LabelDAO] = field(default=List)
    comment: str = field(default='')
    reason: str = field(default='')
    _id: str or ObjectId = field(default=-1)


def generate_attestation_dao(
    user_id: ObjectId or str,
    phase: str,
    entity_id: ObjectId or str,
    type: str,
    labels: list = None,
    comment: str = '',
    _id: str = -1,
    reason: str = '',
    **kwargs
) -> AttestationDAO:
    """Generate AttestationDAO

    Args:
        user_id: User id
        type: `visit-recognition-validation` or `final-review`
        phase: `step-1`, `step-2`, `step-3`
        labels: List of raw Labels
        entity_id: id for document we are creating attestation
        comment: user comment for attestation if any.
        _id: defaults to -1 identifies a newly generated encounter
        reason: enum of reasons attestation was created

    Returns:
        PositionDAO

    """
    if not labels:
        labels = []

    return AttestationDAO(
        user_id=ObjectId(user_id),
        phase=phase,
        labels=[generate_label(**label) for label in labels],
        entity_id=ObjectId(entity_id),
        type=type,
        comment=comment,
        _id=_id,
        reason=reason
    )


def add_encounter_attestation(
    attestation_type: str,
    user_id: str,
    entity_id: str,
    phase: str,
    labels: list,
) -> str:
    """Add Attestation to the attestation collection

    Args:
        attestation_type: `visit-recognition-validation` or `final-review`
        user_id: User id
        entity_id: Encounter id
        phase: phase
        labels: Labels user is attesting too

    Returns:
        objectId as string (hexadecimal)
    """
    try:
        attestation_dao = generate_attestation_dao(
            user_id=user_id,
            type=attestation_type,
            phase=phase,
            labels=labels,
            entity_id=entity_id
        )
        raw_attestation = attestation_dao.as_dao_dic()
        attestation_entry = db[
            ATTESTATION_COLLECTION
        ].insert_one(raw_attestation)
        return str(attestation_entry.inserted_id)
    except Exception as error:
        attestation_v2_logger.exception(error)
        raise Exception(error)


def add_missing_entity_attestation(
    attestation_type: str,
    user_id: str,
    entity_id: str,
    phase: str,
    comment: str,
    reason: str = None,
) -> str:
    """Create an attestation for a missing entity

    Returns:
        objectId as string (hexadecimal)
    """
    try:
        attestation_dao = generate_attestation_dao(
            user_id=user_id,
            type=attestation_type,
            phase=phase,
            comment=comment,
            entity_id=entity_id,
            reason=reason,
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


def get_attestation_dao_by_meta_data(
    user_id,
    entity_id,
    attestation_type,
    phase,
) -> str or None:
    """Get Attestation from Attestation collection by meta data

    Args:
        attestation_type: `visit-recognition-validation` or `final-review`
        user_id: User id
        phase: phase
        entity_id: Entity user is attesting to

    Returns:
        list of AttestationDAOs
    """
    try:
        user_object_id = ObjectId(user_id)
        entity_object_id = ObjectId(entity_id)
        db_filter = {
            USER_ID: user_object_id,
            ENTITY_ID: entity_object_id,
            PHASE: phase,
            TYPE: attestation_type
        }
        raw_attestation = db[
            ATTESTATION_COLLECTION
        ].find_one(db_filter)
        return asdict(generate_attestation_dao(**raw_attestation))
    except Exception as error:
        attestation_v2_logger.exception(error)
