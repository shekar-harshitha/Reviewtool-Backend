# -*- coding: utf-8 -*-
"""app.label_position.models.py
This module performs data CRUD base operations for the label_position collection.
"""
from dataclasses import dataclass, field, asdict
from typing import List
from datetime import datetime, timezone
from bson.json_util import dumps
from bson.objectid import ObjectId
import constants as wfms_const
from app.icd_model_mapping.constants import MODEL_MAPPING_COLLECTION
from manage import microservice_db as db
from app.models import DAOAbstract, MONGO_ID, list_to_dict, models_wrapper
from app.label_position import constants as lp_const
from logger import BaseLogger

logger = BaseLogger('Label Position Models')


# Pieces of Pipeline
pipe_get_label_name = lambda: [
    # lookup labels collection for vr service label names
    {'$lookup':
        {
            'from': 'labels',
            'localField': lp_const.LABEL_ID,
            'foreignField': MONGO_ID,
            'as': 'label_doc'
        }
    },
    # lookup icd labels collection for icd service label names
    {'$lookup':
        {
            'from': MODEL_MAPPING_COLLECTION,
            'localField': lp_const.LABEL_ID,
            'foreignField': MONGO_ID,
            'as': 'icd_label_doc'
        }
    },
    # retain all label_position fields and derive label_name field
    {'$project': {
        '_id': 1,
        'label_id': 1,
        'label_name': {
            '$switch': {
                'branches': [
                    {
                        'case': {'$and': [{'$eq': ['$service','vr']}, {'$ne': ['$label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$label_doc.label', 0]}
                    },
                    {
                        'case': {'$and': [{'$eq': ['$service','icd']}, {'$ne': ['$icd_label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$icd_label_doc.icd_code', 0]}
                    },
                ],
                'default': ""
            },
        },
        'description': {
            '$switch': {
                'branches': [
                    {
                        'case': {'$and': [{'$eq': ['$service', 'vr']}, {'$ne': ['$label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$label_doc.description', 0]}
                    },
                    {
                        'case': {'$and': [{'$eq': ['$service','icd']}, {'$ne': ['$icd_label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$icd_label_doc.description', 0]}
                    },
                ],
                'default': ""
            },
        },
        'plan': {
            '$switch': {
                'branches': [
                    {
                        'case': {'$and': [{'$eq': ['$service','icd']}, {'$ne': ['$icd_label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$icd_label_doc.plan', 0]}
                    },
                ],
                'default': ""
            },
        },
        'cc': {
            '$switch': {
                'branches': [
                    {
                        'case': {'$and': [{'$eq': ['$service','icd']}, {'$ne': ['$icd_label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$icd_label_doc.cc', 0]}
                    },
                ],
                'default': ""
            },
        },
        'v21': {
            '$switch': {
                'branches': [
                    {
                        'case': {'$and': [{'$eq': ['$service','icd']}, {'$ne': ['$icd_label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$icd_label_doc.v21', 0]}
                    },
                ],
                'default': ""
            },
        },
        'v22': {
            '$switch': {
                'branches': [
                    {
                        'case': {'$and': [{'$eq': ['$service','icd']}, {'$ne': ['$icd_label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$icd_label_doc.v22', 0]}
                    },
                ],
                'default': ""
            },
        },
        'v23': {
            '$switch': {
                'branches': [
                    {
                        'case': {'$and': [{'$eq': ['$service','icd']}, {'$ne': ['$icd_label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$icd_label_doc.v23', 0]}
                    },
                ],
                'default': ""
            },
        },
        'v24': {
            '$switch': {
                'branches': [
                    {
                        'case': {'$and': [{'$eq': ['$service','icd']}, {'$ne': ['$icd_label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$icd_label_doc.v24', 0]}
                    },
                ],
                'default': ""
            },
        },
        'v05': {
            '$switch': {
                'branches': [
                    {
                        'case': {'$and': [{'$eq': ['$service','icd']}, {'$ne': ['$icd_label_doc', []]}]},
                        'then': {'$arrayElemAt': ['$icd_label_doc.v05', 0]}
                    },
                ],
                'default': ""
            },
        },
        'medical_record_id': 1,
        'encounter_id': 1,
        'service': 1,
        'locations': 1,
        'deleted': 1,
        'is_valid': 1,
        'boundary': 1,
        'time_stamp': 1,
    }}
]

pipe_get_annotations_from_label_positions = lambda: [
    # if is valid label taking first non-deleted location
    # else if non-valid taking first location
    {'$project': {
        '_id': 1,
        "tag": '$label_name',
        "service": 1,
        "encounter_id": 1,
        "is_valid": 1,
        "location": {'$switch': {
            'branches': [
                {
                    'case': {'$ne': ['$is_valid','no']},
                    'then': {'$first': {
                        '$filter': {
                            'input': '$locations',
                            'as': 'lc',
                            'cond': {"$eq": ["$$lc.deleted", False]}
                        }
                    }}
                },
                {
                    'case': {'$eq': ['$is_valid', 'no']},
                    'then': {'$arrayElemAt': ['$locations', 0]}
                },
            ]
        }}
    }},
    # flattening and adding color
    {'$project': {
        'page_id': {'$toString': '$location.page_id'},
        'start_idx': '$location.start_idx',
        'end_idx': '$location.end_idx',
        'deleted': '$location.deleted',
        'value': '$location.value',
        'created_by': '$location.created_by',
        'time_stamp': '$location.time_stamp',
        'encounter_id': {'$toString': '$encounter_id'},
        'is_valid': '$is_valid',
        'tag': '$tag',
        'color': {
            '$switch': {
                'branches': [
                    {'case': {'$eq': ['$tag', 'Encounter_Start']}, 'then': "yellow"},
                    {'case': {'$eq': ['$tag', 'Encounter_End']}, 'then': "yellow"},
                    {'case': {'$eq': ['$tag', 'DOS_Identifier']}, 'then': "yellow"},
                    {'case': {'$eq': ['$tag', 'DOS']}, 'then': "yellow"},
                    {'case': {'$eq': ['$tag', 'Patient_Name']}, 'then': "#3579F3"},
                    {'case': {'$eq': ['$tag', 'Patient_DOB_Identifier']}, 'then': "#3579F3"},
                    {'case': {'$eq': ['$tag', 'Patient_DOB']}, 'then': "#3579F3"},
                    {'case': {'$eq': ['$tag', 'Provider_Name']}, 'then': "orange"},
                    {'case': {'$eq': ['$tag', 'Provider_Credential']}, 'then': "orange"},
                    {'case': {'$eq': ['$tag', 'Provider_Name_Identifier']}, 'then': "orange"},
                    {'case': {'$eq': ['$service', 'icd']}, 'then': "#7A528D"},
                ],
                'default': ""
            },
        }
    }},
    # mapping key of page_id to value list of label locations for that page ID
    {'$group': {
        '_id': '$page_id',
        'v': {'$push': {
            'key': {'$toString': '$_id'},
            'page_id': '$page_id',
            'start': '$start_idx',
            'end': '$end_idx',
            'value': '$value',
            'created_by': '$created_by',
            'time_stamp': '$time_stamp',
            'encounter_id': '$encounter_id',
            'is_valid': '$is_valid',
            'tag': '$tag',
            'color': '$color',
        }}
    }},
    {'$project': {
        'k': '$_id',
        'v': '$v',
    }}
]


@dataclass
class LabelPositionLocationDAO(DAOAbstract):
    """LabelPositionLocationDAO Object"""
    page_id: ObjectId
    start_idx: int
    end_idx: int
    value: str = field(default='')
    created_by: str = field(default=None)
    deleted: bool = field(default=False)
    time_stamp: datetime = field(default=None)


@dataclass
class LabelPositionDAO(DAOAbstract):
    """LabelPositionDAO Object"""
    medical_record_id: ObjectId
    encounter_id: ObjectId
    label_id: ObjectId
    service: str
    locations: List[LabelPositionLocationDAO] = field(default_factory=[])
    deleted: bool = field(default=False)
    is_valid: str = field(default=None)
    boundary: str = field(default=None)
    time_stamp: datetime = field(default=None)
    _id: ObjectId = field(default=None)


def generate_label_position_dao(
        medical_record_id: str or ObjectId,
        encounter_id: str or ObjectId,
        label_id: str or ObjectId,
        service: str,
        locations: List[dict] = None,
        deleted: bool = False,
        is_valid: str = None,
        boundary: str = None,
        time_stamp: datetime = None,
        _id: str or ObjectId = None,
        **kwargs
) -> LabelPositionDAO:
    """Generate an instance of a LabelPosition data class"""
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)
    if not locations:
        locations = []
    return LabelPositionDAO(
        medical_record_id=ObjectId(medical_record_id),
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


@models_wrapper(
    logger=logger,
    msg='Get Label Positions by Encounter Id',
    details=['encounter_id', 'label_id', 'service', 'is_valid']
)
def get_label_positions_dao(
        encounter_id: str,
        label_id: str or ObjectId = None,
        service: str = None,
        is_valid: str = None,
        deleted: bool = None,
        boundary: bool = None,
        exclude_boundary: bool = None,
        include_label_name: bool = False,
        label_name: str = None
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
        boundary: if true filtering on boundaries
        exclude_boundary: if true filter out boundaries
        include_label_name: bool (default False) (whether to include mapped label name)
        label_name: if true filtering on label_id (Note: only valid search if include_label_name set to True)
    Returns:
        List[dict]
    """
    # initial required filter encounter_id
    db_filter = {lp_const.ENCOUNTER_ID: ObjectId(encounter_id)}
    # adding additional optional filters if specified
    if label_id:
        db_filter[lp_const.LABEL_ID] = ObjectId(label_id)
    if service:
        db_filter[lp_const.SERVICE] = service
    if is_valid:
        if is_valid == lp_const.INVALID:
            db_filter[lp_const.IS_VALID] = {"$eq": lp_const.INVALID}
        else:
            db_filter[lp_const.IS_VALID] = {"$ne": lp_const.INVALID}
    if deleted:
        db_filter[lp_const.DELETED] = deleted
    if boundary:
        db_filter[lp_const.BOUNDARY] = {'$in': [lp_const.BOUNDARY_START, lp_const.BOUNDARY_END]}
    if exclude_boundary:
        db_filter[lp_const.BOUNDARY] = {'$nin': [lp_const.BOUNDARY_START, lp_const.BOUNDARY_END]}
    # db pipeline
    pipeline = [{'$match': db_filter}]
    if include_label_name:
        pipeline.extend(pipe_get_label_name())
    if label_name:
        pipeline.append({'$match': {lp_const.LABEL_NAME: label_name}})
    label_positions_raw = db[lp_const.LABEL_POSITION_COLLECTION].aggregate(pipeline)
    return [dict(label_position_raw) for label_position_raw in label_positions_raw]


@models_wrapper(
    logger=logger,
    msg='Get Label Positions by Medical Record Id',
    details=['medical_record_id', 'label_id', 'service', 'is_valid']
)
def get_label_positions_by_medical_record_id_dao(
        medical_record_id: str,
        label_id: str = None,
        service: str = None,
        is_valid: str = None,
        deleted: bool = None,
        boundary: bool = None,
        include_label_name: bool = False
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
        boundary: if true filtering on boundaries
        include_label_name: bool (default False) (whether to include mapped label name)
    Returns:
        List[dict]
    """
    # initial required filter medical_record_id
    db_filter = {lp_const.MEDICAL_RECORD_ID: ObjectId(medical_record_id)}
    if label_id:
        db_filter[lp_const.LABEL_ID] = ObjectId(label_id)
    if service:
        db_filter[lp_const.SERVICE] = service
    if is_valid:
        if is_valid == lp_const.INVALID:
            db_filter[lp_const.IS_VALID] = {"$eq": lp_const.INVALID}
        else:
            db_filter[lp_const.IS_VALID] = {"$ne": lp_const.INVALID}
    if deleted:
        db_filter[lp_const.DELETED] = deleted
    if boundary:
        db_filter[lp_const.BOUNDARY] = {'$in': [lp_const.BOUNDARY_START, lp_const.BOUNDARY_END]}
    # db pipeline
    pipeline = [{'$match': db_filter}]
    if include_label_name:
        pipeline.extend(pipe_get_label_name())
    label_positions_raw = db[lp_const.LABEL_POSITION_COLLECTION].aggregate(pipeline)
    return [dict(label_position_raw) for label_position_raw in label_positions_raw]


@models_wrapper(
    logger=logger,
    msg='Get Annotations by Encounter Id',
    details=['encounter_id', 'service', 'valid_only']
)
def get_annotations_by_encounter_id_dao(
        encounter_id: str,
        service: str = None,
        valid_only: bool = False,
) -> dict:
    """
    Get annotations from the Encounter collection by id.
    Note annotation is unwrapping of all valid label locations and takes
    the first non-deleted label location
    Args:
        encounter_id: Encounter id
        service: to filter on service (either 'icd' or 'vr')
        valid_only: to filter on only valid label positions
    Returns:
        dict
    """
    # initial required filter encounter_id
    db_filter = {
        lp_const.ENCOUNTER_ID: ObjectId(encounter_id),
    }
    if service is not None:
        db_filter[lp_const.SERVICE] = service
    if valid_only:
        db_filter[lp_const.IS_VALID] = {
            "$ne": lp_const.INVALID,
        }
    # db pipeline
    pipeline = [{'$match': db_filter}]
    pipeline.extend(pipe_get_label_name())
    pipeline.extend(pipe_get_annotations_from_label_positions())
    label_positions_raw = db[lp_const.LABEL_POSITION_COLLECTION].aggregate(pipeline)
    return list_to_dict(label_positions_raw)


@models_wrapper(
    logger=logger,
    msg='Get Annotations by Medical Record Id',
    details=['medical_record_id', 'service', 'boundaries_only', 'valid_only']
)
def get_annotations_by_medical_record_id_dao(
        medical_record_id: str,
        service: str = None,
        boundaries_only: bool = False,
        valid_only: bool = False,
) -> dict:
    """
    Get annotations for the medical record id.
    Note annotation is unwrapping of all valid label locations and takes
    the first non-deleted label location
    Args:
        medical_record_id: MR id
        service: to filter on service (either 'icd' or 'vr')
        boundaries_only: whether to only include boundary label positions
        valid_only: to filter on only valid label positions
    Returns:
        dict
    """
    # initial required filter medical_record_id
    db_filter = {
        lp_const.MEDICAL_RECORD_ID: ObjectId(medical_record_id),
    }
    # optional filters of service and boundary
    if service is not None:
        db_filter[lp_const.SERVICE] = service
    if boundaries_only:
        db_filter[lp_const.BOUNDARY] = {'$in': [lp_const.BOUNDARY_START, lp_const.BOUNDARY_END]}
    if valid_only:
        db_filter[lp_const.IS_VALID] = {
            "$ne": lp_const.INVALID,
        }
    pipeline = [{'$match': db_filter}]
    # get label names
    pipeline.extend(pipe_get_label_name())
    # map to annotations
    pipeline.extend(pipe_get_annotations_from_label_positions())
    label_positions_raw = db[lp_const.LABEL_POSITION_COLLECTION].aggregate(pipeline)
    return list_to_dict(label_positions_raw)


@models_wrapper(
    logger=logger,
    msg='Add Label Position',
    details=['medical_record_id', 'encounter_id', 'label_id', 'service']
)
def add_label_position_dao(
        medical_record_id: str,
        encounter_id: str,
        label_id: str,
        service: str,
        locations: List[dict] = None,
        is_valid: str = None,
        deleted: bool = None,
        boundary: str = None,
        time_stamp: datetime = None,
        _id: str or ObjectId = None,
        **kwargs
) -> str:
    """
    Add LabelPosition to the label_position collection
    Args:
        medical_record_id: Medical Record id
        encounter_id: Encounter id
        label_id: MedicalRecord id
        service: service type (either 'vr' or 'icd'
        locations: list of LabelPositionLocation
        is_valid: str whether is valid (either 'yes', 'no' or None)
        deleted: boolean whether it's deleted
        boundary: str whether 'start' 'end' or neither
        time_stamp: time_stamp added
        _id: in case object ID is provided
        **kwargs: values added to the entity on the service level. (Should be ignored on the model layer)
    Returns:
        objectId as string (hexadecimal)
    """
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)
    label_position_raw = generate_label_position_dao(
        medical_record_id=medical_record_id,
        encounter_id=encounter_id,
        label_id=label_id,
        service=service,
        locations=locations,
        is_valid=is_valid,
        deleted=deleted,
        boundary=boundary,
        time_stamp=time_stamp
    ).as_dao_dic()
    label_position_entry = db[lp_const.LABEL_POSITION_COLLECTION].insert_one(label_position_raw)
    return str(label_position_entry.inserted_id)


@models_wrapper(
    logger=logger,
    msg='Update Label Position',
    details=[
        'label_position.medical_record_id',
        'label_position.encounter_id',
        'label_position.label_id',
        'label_position.service'
    ]
)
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
    label_position_dao = generate_label_position_dao(**label_position)
    db_filter = {MONGO_ID: label_position_dao.__getattribute__(MONGO_ID)}
    raw_label_position = db[lp_const.LABEL_POSITION_COLLECTION] \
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
