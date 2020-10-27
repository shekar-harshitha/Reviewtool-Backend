# -*- coding: utf-8 -*-
"""v2.ocr.models.py

This module perform data CRUD base operations for the pages collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, field, asdict
from bson import ObjectId
from bson.errors import InvalidId
from marshmallow import ValidationError

from manage import microservice_db as db
from v2.medical_record.constants import PAGE_ID, PAGE
from v2.medical_record.models import get_medical_records_record_content
from v2.models import DAOAbstract, MONGO_ID
from v2.ocr.constants import PAGES_COLLECTION


@dataclass
class OCRPageDAO(DAOAbstract):
    """OCR content of a medical_record"""
    medical_record_id: str
    content: str
    _id: ObjectId or str = field(default=-1)


def generate_ocr_page_dao(
    content,
    medical_record_id,
    _id="-1",
) -> OCRPageDAO:
    """Generate an instance of a LabelLocation data class"""
    return OCRPageDAO(
        _id=_id,
        medical_record_id=medical_record_id,
        content=content,
    )


def get_ocr_page_data_by_id(ocr_page_id: str) -> dict:
    """Get OCR data for Given OCRPageDAO id.

    Args:
        ocr_page_id: OCRPage id
    Returns:
        dict representation of an OCRPage
    """
    try:
        _filter = {MONGO_ID: ObjectId(ocr_page_id)}
        raw_ocr_page = db[PAGES_COLLECTION].find_one(_filter)
        return asdict(generate_ocr_page_dao(**raw_ocr_page))
    except Exception as e:
        print(e)
        raise Exception(e)


def get_ocr_page_data_by_page_number(page_number: int, medical_record_id: str) -> dict:
    """Get OCRPageDAO from medical record record content"""
    raw_record_content = get_medical_records_record_content(medical_record_id)
    for record in raw_record_content:
        if record[PAGE] == page_number:
            return get_ocr_page_data_by_id(record[PAGE_ID])

    raise Exception(
        f'PageNumber {page_number} was not found in MedicalRecord with id {medical_record_id}'
    )


def get_ocr_page_number_for_page_id(medical_record_id: str, ocr_page_id: str) -> int:
    """Get page number for given OCRPage id from MedicalRecord.

    Args:
        medical_record_id: MedicalRecord id
        ocr_page_id: OCRPage id

    Returns:
        page number for given OCRPage

    """
    try:
        for page in get_medical_records_record_content(medical_record_id):
            if page[PAGE_ID] == ObjectId(ocr_page_id):
                return page[PAGE]

        raise Exception(f'ocr page id {ocr_page_id} was not found in {medical_record_id}')
    except Exception as e:
        print(e)
        raise Exception(e)


def is_valid_ocr_page_id(ocr_page_id: str, raise_exception: bool = False) -> bool:
    """Validate OCR Page id.

    Args:
        ocr_page_id: data base id
        raise_exception: Defaults to None.
            If True will raise a ValidationError.

    Returns:
        True if the id is found. False if the id is NOT found.

    Raises:
        ValidationError({ocr_page_id} is not a valid OCR Page id.)

    """
    try:
        ocr_page_object_id = ObjectId(ocr_page_id)
    except InvalidId:
        raise ValidationError(f"{ocr_page_id} is not a valid OCR Page id.")

    is_valid = db[PAGES_COLLECTION].find(
        {MONGO_ID: ocr_page_object_id},
        {MONGO_ID: 1}
    )
    if is_valid.count():
        return True

    if raise_exception:
        raise ValidationError(f"{ocr_page_object_id} is not a valid OCR Page id.")

    return False
