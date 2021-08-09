# -*- coding: utf-8 -*-
"""app.ocr.models.py

This module contains the business logic for OCR.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, asdict
from typing import List

from app.medical_record.models import is_valid_medical_record_id
from app.ocr.models import (
    get_ocr_page_dao_by_id,
    is_valid_ocr_page_id,
    add_ocr_page,
    get_ocr_page_dao_by_page_number, get_ocr_page_dao_by_medical_record_id,
)
from logger import BaseLogger
from app.service import service_wrapper

logger = BaseLogger('OCR Service')


@dataclass
class OCRPage:
    """OCR content of a medical_record"""
    _id: str
    medical_record_id: str
    content: str
    html_content: str
    page_number: int

    def get_page_number(self):
        return self.page_number


def generate_ocr_page(
    content,
    page_number,
    html_content=None,
    medical_record_id=None,
    _id="-1",
) -> OCRPage:
    """Generate an instance of a LabelLocation data class"""
    return OCRPage(
        _id=_id,
        medical_record_id=medical_record_id,
        content=content,
        html_content=html_content,
        page_number=page_number,
    )


@service_wrapper(logger=logger, msg='Create OCR Page', details=['medical_record_id', 'page_number'])
def create_ocr_page(
    content,
    html_content,
    medical_record_id,
    page_number,
) -> OCRPage:
    """ Create an OCR page and add to medical

    Create an OCR page for a given MedicalRecord.

    Args:
        content: OCR content of a given MedicalRecord page
        html_content: HTML OCR content of a given MedicalRecord page
        medical_record_id: database id for a given MedicalRecord.
        page_number: Page number oof MedicalRecord OCR text belongs to

    Returns:
        OCRPage as dict
    """
    from app.medical_record.service import get_medical_record_by_id, update_medical_record
    validated_medical_record_id = (
        medical_record_id
        if is_valid_medical_record_id(medical_record_id, True)
        else None
    )

    ocr_page_id = add_ocr_page(
        validated_medical_record_id,
        content,
        html_content,
        page_number,
    )

    if ocr_page_id:
        medical_record = get_medical_record_by_id(validated_medical_record_id)
        medical_record.add_record_content_ids([ocr_page_id])
        update_medical_record(medical_record)
        ocr_page = get_ocr_page_by_id(ocr_page_id, return_raw=True)
        return ocr_page

    raise Exception(f'unable to find ocr_page_id with id:{ocr_page_id} after creation')


@service_wrapper(logger=logger, msg='Get OCR Page By Id', details=['ocr_page_id'])
def get_ocr_page_by_id(ocr_page_id: str, return_raw: bool = None) -> OCRPage or dict:
    """Get an OCRPage data for give OCRPage id.

    Args:
        ocr_page_id: OCRPage id
        return_raw: should be returned as a dict

    Returns:
        OCRPage

    """
    raw_ocr_page = get_ocr_page_dao_by_id(ocr_page_id)
    if not raw_ocr_page:
        raise Exception(f"ocr_page_id id {ocr_page_id} does not exist")

    ocr_page = generate_ocr_page(**raw_ocr_page)
    if return_raw:
        return asdict(ocr_page)

    return ocr_page


@service_wrapper(logger=logger, msg='Get OCR Pages for Encounter Id', details=['encounter_id'])
def get_ocr_pages_for_encounter_id(encounter_id: str):
    """Get all OCRPages for a given Encounter

    Args:
        encounter_id: Encounter id

    Returns:
        OCRPages

    """
    from app.encounter.service import get_encounter_by_id
    from app.label_position.service import get_positions_page_id

    encounter = get_encounter_by_id(encounter_id)
    medical_record_id = encounter.medical_record_id
    start_page, end_page = get_positions_page_id(encounter_id)
    ocr_pages = get_ocr_pages(start_page, end_page, medical_record_id)

    return [asdict(ocr_page) for ocr_page in ocr_pages]


@service_wrapper(logger=logger, msg='Get OCR Pages For Medical Record Id', details=['medical_record_id'])
def get_ocr_page_by_medical_record_id(medical_record_id) -> List[dict]:
    """Get OCRPages for a given MedicalRecord

    Returns:
        List of raw OCRPages
    """
    from app.medical_record.service import get_medical_record_by_id

    medical_record = get_medical_record_by_id(medical_record_id)
    raw_ocr_pages = get_ocr_page_dao_by_medical_record_id(medical_record._id)
    return [asdict(generate_ocr_page(**raw_ocr_page)) for raw_ocr_page in raw_ocr_pages]


@service_wrapper(logger=logger, msg='Get OCR Page by Page Number', details=['page_number', 'medical_record_id'])
def get_ocr_page_by_page_number(page_number: int, medical_record_id: str) -> OCRPage:
    """Get an OCRPage data for give OCRPage id.

    Args:
        page_number: pageNumber for an OCRPage on a MedicalRecord
        medical_record_id : MedicalRecord id

    Returns:
        OCRPage

    """
    raw_ocr_page = get_ocr_page_dao_by_page_number(page_number, medical_record_id)
    return generate_ocr_page(**raw_ocr_page)


@service_wrapper(logger=logger, msg='Get OCR Page Number', details=['ocr_page_id'])
def get_ocr_page_number(ocr_page_id: str) -> int:
    """get ocr page number from OCRPage

    Args:
        ocr_page_id: OCRPage id

    Returns:
        page number for given OCRPage

    """
    ocr_page = get_ocr_page_by_id(ocr_page_id)

    return ocr_page.get_page_number()


@service_wrapper(
    logger=logger,
    msg='Get OCR Pages',
    details=['start_ocr_page_id', 'end_ocr_page_id', 'medical_record_id']
)
def get_ocr_pages(
        start_ocr_page_id: str,
        end_ocr_page_id: str,
        medical_record_id: str
) -> List[OCRPage]:
    """Get OCR pages for a range of page ids

    Args:
        start_ocr_page_id: OCRPage id
        end_ocr_page_id: OCRPage id
        medical_record_id: MedicalRecord id

    Returns:
        list of OCRPages for given range of pages

    """
    ocr_pages = []
    if start_ocr_page_id == end_ocr_page_id:
        ocr_page = get_ocr_page_by_id(start_ocr_page_id)
        ocr_pages.append(ocr_page)
    else:
        start_page_number = get_ocr_page_number(start_ocr_page_id)
        end_page_number = get_ocr_page_number(end_ocr_page_id)
        for page_number in range(start_page_number, end_page_number + 1):
            ocr_page = get_ocr_page_by_page_number(page_number, medical_record_id)
            ocr_pages.append(ocr_page)

    return ocr_pages


@service_wrapper(logger=logger, msg='Validate List of Record Content Id')
def validate_list_of_record_content_id(ocr_page_ids: list = None) -> list:
    """Validates a list of OCR page id

    Args:
        ocr_page_ids: list of OCR Page ids

    Returns:
        List of validated OCR pag ids
    """
    if not ocr_page_ids:
        return []

    return [_id for _id in ocr_page_ids if is_valid_ocr_page_id(_id, True)]
