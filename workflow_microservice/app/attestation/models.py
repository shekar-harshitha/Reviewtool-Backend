# -*- coding: utf-8 -*-
"""app.label.models.py

This module perform data CRUD base operations for the encounter collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import List

import pymongo
from bson.objectid import ObjectId

from manage import microservice_db as db
from app.attestation import attestation_v2_logger
from app.attestation.constants import ATTESTATION_COLLECTION, USER_ID, ENTITY_ID, PHASE, TYPE, IDS
from app.label.models import LabelDAO, generate_label
from app.models import DAOAbstract, MONGO_ID


@dataclass
class AttestationDAO(DAOAbstract):
    """EncounterDAO Attestation Object"""
    user_id: ObjectId or str or None
    phase: str
    entity_id: ObjectId or str
    type: str
    labels: List[LabelDAO] = field(default=List)
    encounter_ids: List[ObjectId] = field(default=List)
    comment: str = field(default='')
    reason: str = field(default='')
    details: dict = field(default=None)
    _id: str or ObjectId = field(default=-1)
    time_stamp: datetime = field(default=None)


def generate_attestation_dao(
    user_id: ObjectId or str or None,
    phase: str,
    entity_id: ObjectId or str,
    type: str,
    labels: list = None,
    encounter_ids: list = None,
    comment: str = '',
    _id: str = -1,
    reason: str = '',
    details: dict = None,
    time_stamp: datetime = None,
    **kwargs
) -> AttestationDAO:
    """Generate AttestationDAO

    Args:
        user_id: User id
        type: attestation enum from type
        phase: attestation enum from phase
        labels: List of raw Labels
        encounter_ids: List of Encounter ids
        entity_id: id for document we are creating attestation
        comment: user comment for attestation if any.
        _id: defaults to -1 identifies a newly generated encounter
        reason: enum of reasons attestation was created
        details: additional data related to attestation
        time_stamp: utc time

    Returns:
        PositionDAO

    """
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)

    if not labels:
        labels = []

    if not encounter_ids:
        encounter_ids = []

    if user_id is not None:
        user_id = ObjectId(user_id)

    return AttestationDAO(
        user_id=user_id,
        phase=phase,
        labels=[generate_label(**label) for label in labels],
        encounter_ids=[ObjectId(encounter_id) for encounter_id in encounter_ids],
        entity_id=ObjectId(entity_id),
        type=type,
        comment=comment,
        _id=_id,
        reason=reason,
        details=details,
        time_stamp=time_stamp
    )


def add_encounter_attestation(
    attestation_type: str,
    user_id: str or None,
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


def add_medical_record_attestation(
    attestation_type: str,
    user_id: str or None,
    entity_id: str,
    phase: str,
    encounter_ids: list,
    details: dict = None
) -> str:
    """Add Attestation for a medical Record to the attestation collection

    Args:
        attestation_type: `visit-recognition-validation` or `final-review`
        user_id: User id
        entity_id: Medical Record id
        phase: phase
        encounter_ids: Labels user is attesting too
        details: additional details related to attestation, default = None

    Returns:
        objectId as string (hexadecimal)
    """
    try:
        attestation_dao = generate_attestation_dao(
            user_id=user_id,
            type=attestation_type,
            phase=phase,
            encounter_ids=encounter_ids,
            entity_id=entity_id,
            details=details
        )
        raw_attestation = attestation_dao.as_dao_dic()
        attestation_entry = db[
            ATTESTATION_COLLECTION
        ].insert_one(raw_attestation)
        return str(attestation_entry.inserted_id)
    except Exception as error:
        attestation_v2_logger.exception(error)
        raise Exception(error)


def add_attestation(
    attestation_type: str,
    user_id: str or None,
    entity_id: str,
    phase: str,
    comment: str,
    reason: str = None,
) -> str:
    """Add Attestation for a medical Record to the attestation collection

    Args:
        attestation_type: attestation_type
        user_id: user_id
        entity_id: Medical Record ID
        phase: phase
        comment: comment
        reason: reason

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


def add_delete_icd_label_attestation(
    user_id: str or None,
    entity_id: str,
    labels: list,
    comment: str,
    reason: str,
    attestation_type: str = None,
    phase: str = None,
) -> str:
    """Create an attestation for a user deleting an ICD code on an Encounter

    Args:
        user_id: User Id
        entity_id: Encounter id
        labels: Labels user is attesting to deleting
        reason: user select enum of reasons
        comment: user entered comment
        attestation_type: final-review-delete-icd-code
        phase: step-1

    Returns:
        DAO id
    """
    if attestation_type is None:
        attestation_type = "final-review-delete-icd-code"

    if phase is None:
        phase = "step-1"

    try:
        attestation_dao = generate_attestation_dao(
            entity_id=entity_id,
            user_id=user_id,
            type=attestation_type,
            phase=phase,
            comment=comment,
            reason=reason,
            labels=labels
        )
        raw_attestation = attestation_dao.as_dao_dic()
        attestation_entry = db[
            ATTESTATION_COLLECTION
        ].insert_one(raw_attestation)
        return str(attestation_entry.inserted_id)
    except Exception as error:
        attestation_v2_logger.exception(error)
        raise Exception(error)


def add_update_icd_label_attestation(
    user_id: str or None,
    entity_id: str,
    labels: list,
    attestation_type: str = None,
    phase: str = None,
) -> str:
    """Create an attestation for a user changing an ICD code on an Encounter

    Args:
        user_id: User Id
        entity_id: Encounter id
        labels: Labels user is attesting to deleting
        attestation_type: final-review-edit-icd-code
        phase: step-1

    Returns:
        DAO id
    """
    if attestation_type is None:
        attestation_type = "final-review-edit-icd-code"

    if phase is None:
        phase = "step-1"

    try:
        attestation_dao = generate_attestation_dao(
            entity_id=entity_id,
            user_id=user_id,
            type=attestation_type,
            phase=phase,
            labels=labels
        )
        raw_attestation = attestation_dao.as_dao_dic()
        attestation_entry = db[
            ATTESTATION_COLLECTION
        ].insert_one(raw_attestation)
        return str(attestation_entry.inserted_id)
    except Exception as error:
        attestation_v2_logger.exception(error)
        raise Exception(error)


def add_add_icd_label_attestation(
    user_id: str or None,
    entity_id: str,
    labels: list,
    attestation_type: str = None,
    phase: str = None,
) -> str:
    """Create an add attestation for a user adding a new ICD code on an Encounter.

    Args:
        user_id: User Id
        entity_id: Encounter id
        labels: Labels user is attesting to deleting
        attestation_type: final-review-edit-icd-code
        phase: step-1

    Returns:
        DAO id
    """
    if attestation_type is None:
        attestation_type = "final-review-add-icd-code"

    if phase is None:
        phase = "step-1"

    try:
        attestation_dao = generate_attestation_dao(
            entity_id=entity_id,
            user_id=user_id,
            type=attestation_type,
            phase=phase,
            labels=labels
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
        entity_id,
        attestation_type,
        phase=None,
        return_latest=True,
) -> dict or None:
    """Get Attestation from Attestation collection by meta data

    Args:
        attestation_type: `visit-recognition-validation` or `final-review`
        phase: phase
        entity_id: Entity user is attesting to
        return_latest: to return latest by time_stamp

    Returns:
        AttestationDAO or None if none are found
    """
    try:
        entity_object_id = ObjectId(entity_id)
        db_filter = {
            ENTITY_ID: entity_object_id,
            TYPE: attestation_type
        }
        if phase:
            db_filter[PHASE] = phase

        if return_latest:
            raw_attestations = db[ATTESTATION_COLLECTION].find(db_filter).sort('time_stamp', pymongo.DESCENDING)
            if raw_attestations:
                raw_attestation = raw_attestations[0]
                return asdict(generate_attestation_dao(**raw_attestation))
        else:
            raw_attestation = db[ATTESTATION_COLLECTION].find_one(db_filter)
            if raw_attestation:
                return asdict(generate_attestation_dao(**raw_attestation))

        return None
    except Exception as error:
        attestation_v2_logger.exception(error)


def create_attestation_dao(**kwargs) -> str:
    """
    Create an Attestation document in the 'attestation' collection.

    Args:
        **kwargs: Attestation meta data

    Returns:
        Attestation Id
    """
    mongo_data = {'time_stamp': datetime.now(tz=timezone.utc), **kwargs}

    # convert ids to ObjectIds
    for _id in IDS:
        if _id in mongo_data:
            mongo_data[_id] = ObjectId(mongo_data[_id])

    attestation_id = db[ATTESTATION_COLLECTION].insert_one(mongo_data).inserted_id

    return str(attestation_id)
