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
from v2.models import DAOAbstract, MONGO_ID
from v2.ocr import ocr_v2_logger
from v2.ocr.constants import PAGES_COLLECTION, MEDICAL_RECORD_ID, PAGE_NUMBER


@dataclass
class OCRPageDAO(DAOAbstract):
    """OCR content of a medical_record"""
    medical_record_id: str
    content: str
    page_number: int
    _id: ObjectId or str = field(default=-1)


def generate_ocr_page_dao(
    medical_record_id: ObjectId or str,
    content: str,
    page_number: int,
    _id="-1",
) -> OCRPageDAO:
    """Generate an instance of a LabelLocation data class"""
    return OCRPageDAO(
        _id=_id,
        medical_record_id=medical_record_id,
        content=content,
        page_number=page_number,
    )


def add_ocr_page(
    medical_record_id: str,
    content: str,
    page_number: int,
) -> str:
    """Add OCR Page to the OCRPage collection

    Args:
        medical_record_id: MedicalRecord database id
        content:  Ocr output for a given MedicalRecord page
        page_number: page number for content on a MedicalRecord

    Returns:
        database id as a string
    """
    try:
        ocr_page_dao = generate_ocr_page_dao(
            medical_record_id,
            content,
            page_number,
        )
        raw_encounter = ocr_page_dao.as_dao_dic()
        encounter_entry = db[
            PAGES_COLLECTION
        ].insert_one(raw_encounter)
        return str(encounter_entry.inserted_id)
    except Exception as error:
        ocr_v2_logger.exception(error)
        raise Exception(error)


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


def get_ocr_page_dao_by_page_number(page_number: int, medical_record_id: str) -> dict:
    """Get an OCRPage for a given OCRPage number and MedicalRecord Id

    Args:
        page_number: page number for OCRPage
        medical_record_id: MedicalRecord OCR page belongs to

    Returns:
        dict representation of an OCR Page
    """
    try:
        _filter = {
            PAGE_NUMBER: page_number,
            MEDICAL_RECORD_ID: ObjectId(medical_record_id),
        }
        raw_ocr_page = db[PAGES_COLLECTION].find_one(_filter)
        return asdict(generate_ocr_page_dao(**raw_ocr_page))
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
