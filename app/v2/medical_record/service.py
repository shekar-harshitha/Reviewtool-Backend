# -*- coding: utf-8 -*-
"""v2.medical_record.service.py

This module contains the business logic for MedicalRecords
"""
from dataclasses import dataclass, field, asdict

from v2.medical_record.models import (
    is_valid_medical_record_id,
    add_medical_record,
    get_medical_record_doa_by_id,
    update_medical_record_dao,
)
from v2.models import MONGO_ID
from v2.ocr.service import validate_list_of_record_content_id


@dataclass
class MedicalRecord:
    """MedicalRecord Object"""
    _id: str
    medical_record_name: str
    s3_url: str
    batch_id: str
    comment: str = field(default='')
    record_content: list = field(default_factory=list)
    total_pages: int = field(default=0)

    def add_record_content_ids(self, record_content: list):
        """Validate and add all ocr page id's"""
        validated_medical_record_ids = validate_list_of_record_content_id(record_content)
        self.record_content += validated_medical_record_ids

    def update_comment(self, comment):
        """Update comment on MedicalRecord"""
        self.comment = comment


def generate_medical_record(
    _id: str,
    medical_record_name: str,
    s3_url: str,
    batch_id: str,
    record_content: list,
    **kwargs,
) -> MedicalRecord:
    """Generate a Medical Record

    Args:
        _id: data base id for a medical record
        medical_record_name: Human readable name
        s3_url: link to s3 url
        batch_id: database id for parent batch
        record_content: list of id's for ocr pages

    Returns:
        MedicalRecord
    """
    total_pages = 0
    if record_content:
        total_pages = len(record_content)

    return MedicalRecord(
        _id=_id,
        medical_record_name=medical_record_name,
        s3_url=s3_url,
        batch_id=batch_id,
        record_content=record_content,
        total_pages=total_pages,
    )


def validate_list_of_medical_record_id(medical_record_ids: list = None) -> list:
    """Validates a list of medical record ids

    Args:
        medical_record_ids: list of MedicalRecord ids or None

    Returns:
        List of validated medical record ids
    """
    if not medical_record_ids:
        return []

    return [_id for _id in medical_record_ids if is_valid_medical_record_id(_id, True)]


def create_medical_record(
    medical_record_name: str,
    s3_url: str,
    batch_id: str,
    record_content: list = None,
) -> dict:
    """Create a MedicalRecord

    Create a MedicalRecord for given record_content.

    Args:
        medical_record_name: Human readable MedicalRecord identifier
        s3_url: link to s3 contain
        batch_id: database id for parent Batch
        record_content: List of OCR pages

    Returns:
        MedicalRecord as dict.
    """
    from v2.batch.service import validate_batch_id
    validated_record_content_ids = validate_list_of_record_content_id(record_content)
    validated_batch_id = batch_id if validate_batch_id(batch_id) else None

    medical_record_id = add_medical_record(
        medical_record_name=medical_record_name,
        s3_url=s3_url,
        batch_id=validated_batch_id,
        record_content=validated_record_content_ids,
    )

    if medical_record_id:
        medical_record = get_medical_record_by_id(medical_record_id, return_raw=True)
        return medical_record

    raise Exception(f'unable to find medical_record_id with id:{medical_record_id} after creation')


def get_medical_record_by_id(_id: str, return_raw: bool = False) -> MedicalRecord or dict:
    """Get MedicalRecord by ID

    Args:
        _id: OCR page id
        return_raw: should be returned as a dict

    Returns:
        MedicalRecord or dict representation
    """
    medical_record_raw = get_medical_record_doa_by_id(_id)
    if not medical_record_raw:
        raise Exception(f"MedicalRecord id {_id} does not exist")

    medical_record = generate_medical_record(**medical_record_raw)
    if return_raw:
        return asdict(medical_record)

    return medical_record


def update_medical_record_by_id(
    medical_record_id: str,
    comment: str = None,
    record_content: list = None
) -> dict:
    """Update MedicalRecord by id

    Args:
        medical_record_id: MedicalRecord id
        comment: comment for medical record
        record_content: list of ocr pag ids

    Returns:
        MedicalRecord id
    """
    medical_record = get_medical_record_by_id(medical_record_id)

    if record_content:
        medical_record.add_record_content_ids(record_content)

    if comment:
        medical_record.update_comment(comment)

    updated_medical_record = update_medical_record_dao(medical_record)

    return asdict(updated_medical_record)


def update_medical_record(medical_record) -> MedicalRecord:
    """Update MedicalRecord

    Returns:
        Updated MedicalRecord
    """
    raw_medical_record = asdict(medical_record)
    medical_record_id = update_medical_record_dao(raw_medical_record)

    if medical_record_id:
        return get_medical_record_by_id(medical_record_id)

    raise Exception(f"MedicalRecord Id:{raw_medical_record[MONGO_ID]} was not updated")
