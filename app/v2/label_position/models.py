# -*- coding: utf-8 -*-
"""v2.label_position.models.py
This module performs data CRUD base operations for the label_position collection.
"""
from dataclasses import dataclass, field, asdict
from typing import List
from datetime import datetime

from bson.json_util import dumps
from bson.objectid import ObjectId
import constants as wfms_const
from manage import microservice_db as db
from v2.models import DAOAbstract, MONGO_ID
from v2.label_position import constants as lp_const
from v2.label_position import label_position_v2_logger



@dataclass
class LabelPositionLocationDAO(DAOAbstract):
    """LabelPositionLocationDAO Object"""
    page_id: ObjectId
    start_idx: int
    end_idx: int
    value: str = field(default='')
    deleted: bool = field(default=False)
    time_stamp: datetime = field(default=datetime.utcnow())


@dataclass
class LabelPositionDAO(DAOAbstract):
    """LabelPositionDAO Object"""
    label_id: ObjectId
    encounter_id: ObjectId
    service: str
    locations: List[LabelPositionLocationDAO] = field(default_factory=[])
    deleted: bool = field(default=False)
    is_valid: str = field(default=None)
    boundary: str = field(default=None)
    time_stamp: datetime = field(default=datetime.utcnow())
    _id: ObjectId = field(default=None)


def generate_label_position_dao(
    encounter_id: str or ObjectId,
    label_id: str or ObjectId,
    service: str,
    locations: List[dict] = None,
    deleted: bool = False,
    is_valid: str = None,
    boundary: str = None,
    time_stamp: datetime = datetime.utcnow(),
    _id: str or ObjectId = None,
) -> LabelPositionDAO:
    """Generate an instance of a LabelPosition data class"""
    if not locations:
        locations = []
    return LabelPositionDAO(
        encounter_id=ObjectId(encounter_id),
        label_id=ObjectId(label_id),
        service=service,
        locations=[generate_label_position_location_dao(**location) for location in locations],
        deleted=deleted,
        is_valid=is_valid,
        boundary=boundary,
        time_stamp=time_stamp,
        _id=ObjectId(_id)
    )


def generate_label_position_location_dao(
    page_id: str or ObjectId,
    start_idx: int,
    end_idx: int,
    **kwargs
) -> LabelPositionLocationDAO:
    """Generate an instance of a LabelPositionLocation data class"""
    return LabelPositionLocationDAO(
        page_id=ObjectId(page_id),
        start_idx=start_idx,
        end_idx=end_idx,
        **kwargs
    )


def get_label_positions_dao(
    encounter_id: str,
    label_id: str or ObjectId = None,
    service: str = None,
    is_valid: str = None,
    deleted: bool = None,
    boundary: bool = None
) -> List[dict]:
    """
    Get label_positions from the Encounter collection by id.
    Args:
        encounter_id: Encounter id
        service: either 'icd' or 'vr' default is None in which case we won't filter on service
        is_valid: either 'yes' or 'no' defaults to None in which case we wont filter on is valid
        boundary: if true only grabbing boundary positions
        label_id: if true filtering on label_id
        deleted: if true filtering on deleted
    Returns:
        List[dict]
    """
    try:
        # initial required filter encounter_id
        db_filter = {lp_const.ENCOUNTER_ID: ObjectId(encounter_id)}
        # adding additional optional filters if specified
        if label_id:
            db_filter[lp_const.LABEL_ID] = ObjectId(label_id)
        if service:
            db_filter[lp_const.SERVICE] = service
        if is_valid:
            db_filter[lp_const.IS_VALID] = is_valid
        if deleted:
            db_filter[lp_const.DELETED] = deleted
        if boundary:
            db_filter[lp_const.BOUNDARY] = {'$in':[lp_const.BOUNDARY_START,lp_const.BOUNDARY_END]}
        # db query
        label_positions_raw = db[lp_const.LABEL_POSITIONS_COLLECTION].find(db_filter)
        # map to dict object
        return [asdict(generate_label_position_dao(**label_position_raw)) for label_position_raw in label_positions_raw]
    except Exception as error:
        label_position_v2_logger.exception(error)
        raise Exception(error)


def get_label_positions_by_medical_record_id_dao(
    medical_record_id: str,
    label_id: str = None,
    service: str = None,
    is_valid: str = None,
    deleted: bool = None,
    boundary: bool = None
) -> List[dict]:
    """
    Gets labels pertaining to medical record ID with additional optional filters
    Args:
        medical_record_id: Medical Record ID id
        service: either 'icd' or 'vr' default is None in which case we won't filter on service
        is_valid: either 'yes' or 'no' defaults to None in which case we wont filter on is valid
        boundary: if true only grabbing boundary positions
        label_id: if true filtering on label_id
        deleted: if true filtering on deleted
    Returns:
        List[dict]
    """
    try:
        # initial required filter encounter_id
        mr_filter = {lp_const.MEDICAL_RECORD_ID: ObjectId(medical_record_id)}
        # adding additional optional filters if specified
        lp_filter = {}
        if label_id:
            lp_filter[lp_const.LABEL_ID] = ObjectId(label_id)
        if service:
            lp_filter[lp_const.SERVICE] = service
        if is_valid:
            lp_filter[lp_const.IS_VALID] = is_valid
        if deleted:
            lp_filter[lp_const.DELETED] = deleted
        if boundary:
            lp_filter[lp_const.BOUNDARY] = {'$in':[lp_const.BOUNDARY_START,lp_const.BOUNDARY_END]}
        # get encounter_ids for medical record
        encounter_ids_for_mr = db[lp_const.ENCOUNTER_COLLECTION].find(mr_filter).distinct(wfms_const.MONGO_ID)
        # use encounter_ids_for_mr to get associated labels
        lp_filter[lp_const.ENCOUNTER_ID] = {'$in':encounter_ids_for_mr}
        label_positions_raw = db[lp_const.LABEL_POSITIONS_COLLECTION].find(lp_filter)
        # map to dict object
        return [asdict(generate_label_position_dao(**label_position_raw)) for label_position_raw in label_positions_raw]
    except Exception as error:
        label_position_v2_logger.exception(error)
        raise Exception(error)


def add_label_position_dao(
    encounter_id: str,
    label_id: str,
    service: str,
    locations: List[dict] = None,
    is_valid: str = None,
    deleted: bool = None,
    boundary: str = None,
    time_stamp: datetime = datetime.utcnow(),
    _id: str or ObjectId = None
) -> str:
    """
    Add LabelPosition to the label_position collection
    Args:
        encounter_id: Encounter id
        label_id: MedicalRecord id
        service: service type (either 'vr' or 'icd'
        locations: list of LabelPositionLocation
        is_valid: str whether is valid (either 'yes', 'no' or None)
        deleted: boolean whether it's deleted
        boundary: str whether 'start' 'end' or neither
        time_stamp: time_stamp added
        _id: in case object ID is provided
    Returns:
        objectId as string (hexadecimal)
    """
    try:
        label_position_raw = generate_label_position_dao(
            encounter_id=encounter_id,
            label_id=label_id,
            service=service,
            locations=locations,
            is_valid=is_valid,
            deleted=deleted,
            boundary=boundary,
            time_stamp=time_stamp
        ).as_dao_dic()
        label_position_entry = db[lp_const.LABEL_POSITIONS_COLLECTION].insert_one(label_position_raw)
        return str(label_position_entry.inserted_id)
    except Exception as error:
        label_position_v2_logger.exception(error)
        raise Exception(error)


def update_label_position_dao(
    label_position: dict
) -> str or None:
    """
    Update LabelPosition document in the label_position collection
    Args:
        label_position: dict representation of a LabelPosition
    Returns:
        updated LabelPosition id
    """
    try:
        label_position_dao = generate_label_position_dao(**label_position)
        db_filter = {MONGO_ID: label_position_dao.__getattribute__(MONGO_ID)}
        raw_label_position = db[lp_const.LABEL_POSITIONS_COLLECTION]\
            .update_one(
                db_filter,
                {
                    "$set": label_position_dao.as_dao_dic()
                },
                upsert=True,
            )
        if raw_label_position.matched_count > 0:
            return str(label_position_dao._id)
        return None
    except Exception as error:
        label_position_v2_logger.exception(error)
        raise Exception(error)