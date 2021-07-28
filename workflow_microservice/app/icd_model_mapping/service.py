# -*- coding: utf-8 -*-
"""app.label.service.py

This module contains the business logic for Labels
"""
from dataclasses import dataclass, asdict

from app.service import service_wrapper
from logger import BaseLogger
from app.errors import EntityNotFound
from app.icd_model_mapping.models import (
    get_icd_label_by_id,
    get_id_for_icd_label_by_icd_code,
    get_id_for_icd_label_by_description,
)

logger = BaseLogger('ICD Model Mapping Service')


# Domain Schemas
@dataclass
class ICDLabelMetaData:
    _id: str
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


def generate_icd_label_meta_data(
    _id: str,
    icd_code: str,
    description: str,
    plan: str,
    cc: str or None,
    v21: str or None,
    v22: str or None,
    v23: str or None,
    v24: str or None,
    v05: str or None,
    year: str,
    **kwargs
) -> ICDLabelMetaData:
    """Generate an instance of a LabelLocation data class"""
    return ICDLabelMetaData(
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


@service_wrapper(
    logger=logger,
    msg='Get ICD Label Metadata',
    details=['plan', 'year', '_id', 'icd_code', 'description']
)
def get_icd_label_meta_data(
    plan: str,
    year: str,
    _id: str = None,
    icd_code: str = None,
    description: str = None,
) -> dict:
    """Get ICD Label Meta Data for Given search params

    Args:
        plan: either MA or Commercial types
        year: Model Mapping year
        _id: ICD label Database id
        icd_code: ICD Code
        description: ICD Code description

    Returns:
        ICD Label as dict
    """
    if _id:
        raw_icd_label = get_icd_meta_data_by_id(_id, return_raw=True)
    elif icd_code:
        raw_icd_label = get_icd_meta_data_by_icd_code(plan, icd_code, year, return_raw=True)
    elif description:
        raw_icd_label = get_icd_meta_data_by_description(plan, description, year, return_raw=True)
    else:
        raise Exception(f"_id: {_id}, icd_code: {icd_code}, and description {description} "
                        f"can't all be left blank")

    return raw_icd_label


@service_wrapper(logger=logger, msg='Get ICD Label Metadata by Id', details=['icd_label_id'])
def get_icd_meta_data_by_id(icd_label_id: str, return_raw=False) -> ICDLabelMetaData or dict:
    """Get icd label by id"""
    raw_icd_label_dao = get_icd_label_by_id(icd_label_id)
    if not raw_icd_label_dao:
        raise Exception(f"icd label id:{icd_label_id} does not exist")

    icd_label = generate_icd_label_meta_data(**raw_icd_label_dao)
    if return_raw:
        return asdict(icd_label)

    return icd_label


@service_wrapper(logger=logger, msg='Get ICD Metadata by ICD Code', details=['plan', 'icd_code', 'year'])
def get_icd_meta_data_by_icd_code(
    plan: str,
    icd_code: str,
    year: str,
    return_raw=False
) -> ICDLabelMetaData or dict:
    """Get icd label by icd_code and year"""
    raw_icd_label_dao = get_id_for_icd_label_by_icd_code(plan, icd_code, year)
    if not raw_icd_label_dao:
        raise EntityNotFound(f"icd label with icd_code:{icd_code} and year:{year} does not exist")

    icd_label = generate_icd_label_meta_data(**raw_icd_label_dao)
    if return_raw:
        return asdict(icd_label)

    return icd_label


@service_wrapper(logger=logger, msg='Get ICD Metadata by Description', details=['plan', 'description', 'year'])
def get_icd_meta_data_by_description(
    plan: str,
    description: str,
    year: str,
    return_raw=False,
) -> ICDLabelMetaData or dict:
    """Get icd label by description and year"""
    raw_icd_label_dao = get_id_for_icd_label_by_description(plan, description, year)
    if not raw_icd_label_dao:
        raise Exception(f"icd label with description:{description} and year:{year} does not exist")

    icd_label = generate_icd_label_meta_data(**raw_icd_label_dao)
    if return_raw:
        return asdict(icd_label)

    return icd_label
