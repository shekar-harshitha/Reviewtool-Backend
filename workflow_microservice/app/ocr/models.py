# -*- coding: utf-8 -*-
"""app.ocr.models.py

This module perform data CRUD base operations for the pages collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, field, asdict
from typing import Generator

from bson import ObjectId
from bson.errors import InvalidId
from marshmallow import ValidationError

from manage import microservice_db as db
from app.encounter.constants import ENCOUNTERS_COLLECTION
from app.models import DAOAbstract, MONGO_ID
from app.ocr import ocr_v2_logger
from app.ocr.constants import PAGES_COLLECTION, MEDICAL_RECORD_ID, PAGE_NUMBER


@dataclass
class OCRPageDAO(DAOAbstract):
    """OCR content of a medical_record"""
    medical_record_id: ObjectId or str
    content: str
    page_number: int
    start_idx: int
    end_idx: int
    _id: ObjectId or str = field(default=-1)


def generate_ocr_page_dao(
    medical_record_id: ObjectId or str,
    content: str,
    page_number: int,
    start_idx: int = None,
    end_idx: int = None,
    _id: str or ObjectId = -1,
) -> OCRPageDAO:
    """Generate an instance of a LabelLocation data class"""
    return OCRPageDAO(
        _id=_id,
        medical_record_id=ObjectId(medical_record_id),
        content=content,
        page_number=page_number,
        start_idx=start_idx,
        end_idx=end_idx
    )


def add_ocr_page(
    medical_record_id: str,
    content: str,
    page_number: int,
    start_idx: int,
    end_idx: int,
) -> str:
    """Add OCR Page to the OCRPage collection

    Args:
        medical_record_id: MedicalRecord database id
        content:  Ocr output for a given MedicalRecord page
        page_number: page number for content on a MedicalRecord
        start_idx: Starting index of page within medical record
        end_idx: Ending index of page within the medical record

    Returns:
        database id as a string
    """
    try:
        ocr_page_dao = generate_ocr_page_dao(
            medical_record_id,
            content,
            page_number,
            start_idx,
            end_idx
        )
        raw_encounter = ocr_page_dao.as_dao_dic()
        encounter_entry = db[
            PAGES_COLLECTION
        ].insert_one(raw_encounter)
        return str(encounter_entry.inserted_id)
    except Exception as error:
        ocr_v2_logger.exception(error)
        raise Exception(error)


def get_ocr_page_dao_by_id(ocr_page_id: str) -> dict:
    """Get OCR data for Given OCRPageDAO id.

    Args:
        ocr_page_id: OCRPage id
    Returns:
        dict representation of an OCRPage
    """
    try:
        _filter = {MONGO_ID: ObjectId(ocr_page_id)}
        raw_ocr_page = db[PAGES_COLLECTION].find_one(_filter)
        if not raw_ocr_page:
            raise Exception(f'OCRPage:{ocr_page_id} is not a valid OCRPage Id')
        return asdict(generate_ocr_page_dao(**raw_ocr_page))
    except Exception as error:
        ocr_v2_logger.exception(error)
        raise Exception(error)


def get_ocr_page_dao_by_page_number(page_number: int, medical_record_id: str) -> dict:
    """Get an OCRPage for a given OCRPage number and MedicalRecord Id

    Args:
        page_number: page number for OCRPage
        medical_record_id: MedicalRecord OCR page belongs to

    Returns:
        dict representation of an OCR Page
    """
    try:
        medical_record_object_id = ObjectId(medical_record_id)
    except InvalidId:
        raise ValidationError(f"{medical_record_id} is not a valid MedicalRecord Id.")

    try:
        _filter = {
            PAGE_NUMBER: page_number,
            MEDICAL_RECORD_ID: medical_record_object_id,
        }
        raw_ocr_page = db[PAGES_COLLECTION].find_one(_filter)
        return asdict(generate_ocr_page_dao(**raw_ocr_page))
    except Exception as error:
        ocr_v2_logger.exception(error)
        raise Exception(error)


def get_ocr_page_dao_by_medical_record_id(medical_record_id: str) -> Generator:
    """Get an OCRPages for a MedicalRecord Id

    Args:
        medical_record_id: MedicalRecord OCR page belongs to

    Returns:
        Generator of raw ocr pages for a medical_record
    """
    try:
        medical_record_id = ObjectId(medical_record_id)
    except InvalidId:
        raise ValidationError(f"{medical_record_id} is not a valid MedicalRecord Id.")

    try:
        _filter = {
            MEDICAL_RECORD_ID: medical_record_id,
        }
        raw_ocr_pages = db[PAGES_COLLECTION].find(_filter)
        # TECH DEBT FILTERING OUT UNUSED BATCHES INCORRECT DATA MODELS
        filtered_raw_ocr_pages = filtered_ocr_page_daos(raw_ocr_pages)
        return filtered_raw_ocr_pages
    except Exception as error:
        ocr_v2_logger.exception(error)
        raise Exception(error)


def filtered_ocr_page_daos(raw_ocr_page_daos: list) -> Generator:
    """Generator of filtered pages

    Args:
        raw_ocr_page_daos: list of raw OCRPages

    Returns:
        generator of filtered raw_ocr_page_dao
    """
    keys_to_filter = ('timeStamp', 'patientID')
    for raw_ocr_page in raw_ocr_page_daos:
        should_continue = False
        for key in keys_to_filter:
            if key in raw_ocr_page:
                ocr_v2_logger.warning(
                    f"Improper OCRPage was found in the pages collection."
                    + f" id: {raw_ocr_page['_id']} contains filtered key {key}"
                )
                should_continue = True
                break

        if should_continue:
            continue

        yield raw_ocr_page


def is_page_linked_to_medical_record(page_id: str, medical_record_id: str) -> bool:
    """Validate page and medical record are linked.

    Args:
        page_id: data base id for page
        medical_record_id: data base id for page

    Returns:
        bool - True if records are linked, False otherwise.

    """
    try:
        page_object_id = ObjectId(page_id)
    except InvalidId:
        raise ValidationError(f"{page_id} is not a valid Object id.")

    try:
        medical_record_object_id = ObjectId(medical_record_id)
    except InvalidId:
        raise ValidationError(f"{medical_record_id} is not a valid Object id.")

    is_valid = db[PAGES_COLLECTION].find(
        {
            MONGO_ID: page_object_id,
            MEDICAL_RECORD_ID: medical_record_object_id
        },
        {MONGO_ID: 1}
    )

    if is_valid.count():
        return True

    return False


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

    try:
        is_valid = db[PAGES_COLLECTION].find(
            {MONGO_ID: ocr_page_object_id},
            {MONGO_ID: 1}
        )
        if is_valid.count():
            return True

        if raise_exception:
            raise ValidationError(f"{ocr_page_object_id} is not a valid OCR Page id.")

        return False
    except Exception as error:
        ocr_v2_logger.exception(error)
        raise Exception(error)
