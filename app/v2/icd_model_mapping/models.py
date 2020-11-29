# -*- coding: utf-8 -*-
"""v2.label.models.py

This module perform data CRUD base operations for the encounter collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, field, asdict
from bson.objectid import ObjectId
from bson.errors import InvalidId
from marshmallow import ValidationError

from manage import microservice_db as db
import constants as constant
from v2.models import DAOAbstract, MONGO_ID
from v2.icd_model_mapping import icd_label_v2_logger
from v2.icd_model_mapping.constants import ICD_CODE, MODEL_MAPPING_COLLECTION, MEDICARE_MODEL_MAPPING_COLLECTION, YEAR, DESCRIPTION


# Domain Schemas


@dataclass
class ICDLabelMetaDataDAO(DAOAbstract):
    icd_code: str
    description: str
    cc: str
    year: str
    _id: ObjectId or str = field(default=-1)

def generate_icd_label_meta_data(
    icd_code: str,
    description: str,
    cc: str,
    year: str,
    _id: str = -1,
    **kwargs
) -> ICDLabelMetaDataDAO:
    """Generate an instance of a ICDLabelMetaDataDAO data class"""
    return ICDLabelMetaDataDAO(
        _id=_id,
        icd_code=icd_code,
        description=description,
        cc=cc,
        year=year
    )


def get_icd_label_by_id(_id: str) -> dict:
    """Get icd label from icd label collection by label id"""
    try:
        icd_label_object_id = ObjectId(_id)
        db_filter = {MONGO_ID: icd_label_object_id}
        raw_icd_label = db[
            MODEL_MAPPING_COLLECTION
        ].find_one(db_filter)
        if raw_icd_label == None:
            raw_icd_label = db[
                MEDICARE_MODEL_MAPPING_COLLECTION
            ].find_one(db_filter)
        return asdict(generate_icd_label_meta_data(**raw_icd_label))
    except Exception as error:
        icd_label_v2_logger.exception(error)
        raise Exception(error)


def get_id_for_icd_label_by_icd_code(icd_code: str, year: str) -> dict:
    """Get icd label from icd label collection by icd_code and year"""
    try:
        db_filter = {ICD_CODE: str(icd_code), YEAR: str(year)}
        raw_icd_label = db[
            MODEL_MAPPING_COLLECTION
        ].find_one(db_filter)
        if raw_icd_label == None:
            db_filter = {ICD_CODE: str(icd_code), YEAR: str('2020') if int(year) < 2020 else str(year)}
            raw_icd_label = db[
                MEDICARE_MODEL_MAPPING_COLLECTION
            ].find_one(db_filter)
        if raw_icd_label == None:            
            return {"_id": None, "icd_code": icd_code, "year": year, "cc": None, "description": None}
        return asdict(generate_icd_label_meta_data(**raw_icd_label))
    except Exception as error:
        icd_label_v2_logger.exception(error)
        raise Exception(error)


def get_id_for_icd_label_by_description(description: str, year: str) -> dict:
    """Get label from label collection by description and year"""
    try:
        db_filter = {DESCRIPTION: description, YEAR: year}
        raw_icd_label = db[
            MODEL_MAPPING_COLLECTION
        ].find_one(db_filter)
        return asdict(generate_icd_label_meta_data(**raw_icd_label))
    except Exception as error:
        icd_label_v2_logger.exception(error)
        raise Exception(error)
