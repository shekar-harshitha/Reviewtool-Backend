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
from app.models import DAOAbstract, MONGO_ID, models_wrapper
from app.ocr.constants import PAGES_COLLECTION, MEDICAL_RECORD_ID, PAGE_NUMBER
from logger import BaseLogger

logger = BaseLogger('OCR Models')


@dataclass
class OCRPageDAO(DAOAbstract):
    """OCR content of a medical_record"""
    medical_record_id: ObjectId or str
    content: str
    page_number: int
    html_content: str = field(default=None)
    _id: ObjectId or str = field(default=-1)


def generate_ocr_page_dao(
    medical_record_id: ObjectId or str,
    content: str,
    page_number: int,
    html_content: str = None,
    _id: str or ObjectId = -1,
) -> OCRPageDAO:
    """Generate an instance of a LabelLocation data class"""
    return OCRPageDAO(
        _id=_id,
        medical_record_id=ObjectId(medical_record_id),
        content=content,
        html_content=html_content,
        page_number=page_number,
    )


@models_wrapper(logger=logger, msg='Add OCR Page', details=['medical_record_id', 'page_number'])
def add_ocr_page(
    medical_record_id: str,
    content: str,
    html_content: str,
    page_number: int,
) -> str:
    """Add OCR Page to the OCRPage collection

    Args:
        medical_record_id: MedicalRecord database id
        content:  Ocr output for a given MedicalRecord page
        html_content: HTML Ocr output for a given MedicalRecord page
        page_number: page number for content on a MedicalRecord

    Returns:
        database id as a string
    """
    ocr_page_dao = generate_ocr_page_dao(
        medical_record_id,
        content,
        page_number,
        html_content,
    )
    raw_encounter = ocr_page_dao.as_dao_dic()
    encounter_entry = db[
        PAGES_COLLECTION
    ].insert_one(raw_encounter)
    return str(encounter_entry.inserted_id)


@models_wrapper(logger=logger, msg='Get OCR Page by Id', details=['ocr_page_id'])
def get_ocr_page_dao_by_id(ocr_page_id: str) -> dict:
    """Get OCR data for Given OCRPageDAO id.

    Args:
        ocr_page_id: OCRPage id
    Returns:
        dict representation of an OCRPage
    """
    _filter = {MONGO_ID: ObjectId(ocr_page_id)}
    raw_ocr_page = db[PAGES_COLLECTION].find_one(_filter)
    if not raw_ocr_page:
        raise Exception(f'OCRPage:{ocr_page_id} is not a valid OCRPage Id')
    return asdict(generate_ocr_page_dao(**raw_ocr_page))


@models_wrapper(logger=logger, msg='Get OCR Page by Page Number', details=['page_number', 'medical_record_id'])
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
    _filter = {
        PAGE_NUMBER: page_number,
        MEDICAL_RECORD_ID: medical_record_object_id,
    }
    raw_ocr_page = db[PAGES_COLLECTION].find_one(_filter)
    return asdict(generate_ocr_page_dao(**raw_ocr_page))


@models_wrapper(logger=logger, msg='Get OCR Pages by Medical Record Id', details=['medical_record_id'])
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
    _filter = {
        MEDICAL_RECORD_ID: medical_record_id,
    }
    raw_ocr_pages = db[PAGES_COLLECTION].find(_filter)
    # TECH DEBT FILTERING OUT UNUSED BATCHES INCORRECT DATA MODELS
    filtered_raw_ocr_pages = filtered_ocr_page_daos(raw_ocr_pages)
    return filtered_raw_ocr_pages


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
                logger.warning(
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


@models_wrapper(logger=logger, msg='Is Valid OCR Page Id', details=['ocr_page_id'])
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
        logger.exception('Unable to Find OCR Page', {'page_id': ocr_page_id})
        raise ValidationError(f"{ocr_page_object_id} is not a valid OCR Page id.")

    return False
