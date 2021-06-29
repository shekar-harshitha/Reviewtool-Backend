# -*- coding: utf-8 -*-
"""app.label.service.py

This module contains the business logic for Labels
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import List, TypeVar, Type
from logger import BaseLogger
from app.label.models import (
    get_id_for_label_by_label_name,
    get_label_dao_by_id,
    get_all_label_daos,
)
from app.service import service_wrapper

T = TypeVar('T')

logger = BaseLogger('Label Service')


# Domain Schemas
@dataclass
class LabelLocation:
    """Encounter Label Location Object"""
    page_id: str
    start_idx: int
    end_idx: int
    value: str = field(default='')
    created_by: str = field(default=None)
    deleted: bool = field(default=False)
    time_stamp: datetime = field(default=None)


@dataclass
class Label:
    """Encounter Label Object"""
    label_id: str
    locations: List[LabelLocation]
    is_valid: str = field(default=None)
    deleted: bool = field(default=False)
    time_stamp: datetime = field(default=None)

    def update_is_valid(self: Type[T], is_valid: str) -> T:
        self.is_valid = is_valid
        return self

    def update_deleted(self: Type[T], deleted: bool) -> T:
        self.deleted = deleted
        return self


@dataclass
class LabelMetaData:
    _id: str
    label: str
    description: str


def generate_label_location(
    page_id: str,
    start_idx,
    end_idx,
    **kwargs
) -> LabelLocation:
    """Generate an instance of a LabelLocation data class"""
    kwargs['time_stamp'] = kwargs.get('time_stamp') if kwargs.get('time_stamp') is not None else datetime.now(tz=timezone.utc)
    return LabelLocation(
        page_id=str(page_id),
        start_idx=start_idx,
        end_idx=end_idx,
        **kwargs
    )


def generate_label(
    label_id: str,
    locations: list,
    deleted: bool = None,
    is_valid: str = None,
    time_stamp: datetime = None,
) -> Label:
    """Generate an instance of a Label data class"""
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)
    return Label(
        label_id=str(label_id),
        locations=[generate_label_location(**location) for location in locations],
        deleted=deleted,
        is_valid=is_valid,
        time_stamp=time_stamp
    )


def generate_label_meta_data(_id, label, description) -> LabelMetaData:
    """Generate an instance of a LabelLocation data class"""
    return LabelMetaData(_id=str(_id), label=label, description=description)


def get_id_for_label_name(label_name:str) -> str:
    """Get id for given label name"""
    return get_id_for_label_by_label_name(label_name)


def generate_label_by_label_name(
        label_name: str, page_id: str, start_idx: int, end_idx: int
) -> Label:
    """Generate an label with given label name as id"""
    label_id = get_id_for_label_name(label_name)
    locations = [
        {"page_id": page_id, "start_idx": start_idx, "end_idx": end_idx}
    ]
    label = generate_label(label_id, locations, is_valid=False, deleted=False)

    return label


@service_wrapper(logger=logger, msg='Get All Labels Metadata')
def get_all_labels_meta_data() -> list:
    """Get all Label Meta Data

    Returns:
        raw LabelMetaData
    """
    raw_labels = [asdict(generate_label_meta_data(**label)) for label in get_all_label_daos()]
    return raw_labels


@service_wrapper(logger=logger, msg='Get Labels Metadata by Id', details=['label_id'])
def get_label_meta_data(label_id: str) -> dict:
    """Get Label Meta Data for Given Label id

    Args:
        label_id: LabelMetaData id

    Returns:
        dict representation of LabelMetaData
    """
    raw_label = get_label_dao_by_id(label_id)
    return raw_label
