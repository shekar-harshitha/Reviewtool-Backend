# -*- coding: utf-8 -*-
"""app.label.models.py

This module perform data CRUD base operations for the encounter collection.

TODO: 23209 clean up exception handling
"""
import re
from dataclasses import dataclass, field, asdict
from bson.objectid import ObjectId
from bson.errors import InvalidId
from marshmallow import ValidationError
from logger import BaseLogger
from manage import microservice_db as db
import constants as constant
from app.models import DAOAbstract, MONGO_ID, models_wrapper
from app.icd_model_mapping.constants import ICD_CODE, MODEL_MAPPING_COLLECTION, YEAR, DESCRIPTION, PLAN

logger = BaseLogger('ICD Model Mapping Models')


# Domain Schemas


@dataclass
class ICDLabelMetaDataDAO(DAOAbstract):
    icd_code: str
    description: str
    plan: str
    cc: str or None
    v21: str or None
    v22: str or None
    v23: str or None
    v24: str or None
    v05: str or None
    year: str
    _id: ObjectId or str = field(default=-1)


def generate_icd_label_meta_data(
    icd_code: str,
    description: str,
    plan: str,
    cc: str = None,
    v21: str = None,
    v22: str = None,
    v23: str = None,
    v24: str = None,
    v05: str = None,
    year: str = None,
    _id: str = -1,
    **kwargs
) -> ICDLabelMetaDataDAO:
    """Generate an instance of a ICDLabelMetaDataDAO data class"""
    return ICDLabelMetaDataDAO(
        _id=_id,
        icd_code=icd_code,
        description=description,
        plan=plan,
        cc=cc,
        v21=v21,
        v22=v22,
        v23=v23,
        v24=v24,
        v05=v05,
        year=year
    )


@models_wrapper(logger=logger, msg='Get ICD Label by Id', details=['_id'])
def get_icd_label_by_id(_id: str) -> dict:
    """Get icd label from icd label collection by label id"""
    icd_label_object_id = ObjectId(_id)
    db_filter = {MONGO_ID: icd_label_object_id}
    raw_icd_label = db[
        MODEL_MAPPING_COLLECTION
    ].find_one(db_filter)
    return asdict(generate_icd_label_meta_data(**raw_icd_label))


@models_wrapper(logger=logger, msg='Get ICD Label by ICD Code', details=['plan', 'icd_code', 'year'])
def get_id_for_icd_label_by_icd_code(plan: str, icd_code: str, year: str) -> dict or None:
    """Get icd label from icd label collection by icd_code and year"""
    icd_query = re.compile('^' + re.escape(icd_code) + '$', re.IGNORECASE)
    db_filter = {PLAN: plan, ICD_CODE: icd_query, YEAR: str(year)}
    raw_icd_label = db[
        MODEL_MAPPING_COLLECTION
    ].find_one(db_filter)
    if raw_icd_label:
        return asdict(generate_icd_label_meta_data(**raw_icd_label))

    return None


@models_wrapper(logger=logger, msg='Get Id for ICD Label by Description', details=['plan', 'description', 'year'])
def get_id_for_icd_label_by_description(plan: str, description: str, year: str) -> dict:
    """Get label from label collection by description and year"""
    db_filter = {PLAN: plan, DESCRIPTION: description, YEAR: year}
    raw_icd_label = db[
        MODEL_MAPPING_COLLECTION
    ].find_one(db_filter)
    return asdict(generate_icd_label_meta_data(**raw_icd_label))
