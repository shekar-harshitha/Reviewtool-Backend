# -*- coding: utf-8 -*-
"""v2.ocr.models.py

This module contains the business logic for OCR.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List

from v2.ocr.models import (
    get_ocr_page_data_by_id,
    get_ocr_page_number_for_page_id,
    get_ocr_page_data_by_page_number, is_valid_ocr_page_id
)


@dataclass
class OCRPage:
    """OCR content of a medical_record"""
    _id: str
    medical_record_id: str
    content: str
    page_number: int
    time_stamp: datetime = field(default_factory=datetime.now())


# noinspection PyPep8Naming
def generate_ocr_page(
    content,
    page_number,
    medical_record_id=None,
    _id="-1",
    time_stamp=None,
    timeStamp=None,
    patientID=None
) -> OCRPage:
    """Generate an instance of a LabelLocation data class"""
    medical_record_id = patientID if patientID else medical_record_id
    time_stamp = timeStamp if timeStamp else time_stamp
    return OCRPage(
        _id=_id,
        medical_record_id=medical_record_id,
        content=content,
        page_number=page_number,
        time_stamp=time_stamp
    )


def get_ocr_page_by_id(ocr_page_id: str, page_number: int) -> OCRPage:
    """Get an OCRPage data for give OCRPage id.

    Args:
        ocr_page_id: OCRPage id
        page_number: OCRPage number

    Returns:
        OCRPage

    """
    raw_ocr_page = get_ocr_page_data_by_id(ocr_page_id)
    return generate_ocr_page(**raw_ocr_page, page_number=page_number)


def get_ocr_page_by_page_number(page_number: int, medical_record_id: str) -> OCRPage:
    """Get an OCRPage data for give OCRPage id.

    Args:
        page_number: pageNumber for an OCRPage on a MedicalRecord
        medical_record_id : MedicalRecord id

    Returns:
        OCRPage

    """
    raw_ocr_page = get_ocr_page_data_by_page_number(page_number, medical_record_id)
    return generate_ocr_page(**raw_ocr_page, page_number=page_number)


def get_ocr_page_number(ocr_page_id: str, medical_record_id: str) -> int:
    """get ocr page number from MedicalRecord

    Args:
        ocr_page_id: OCRPage id
        medical_record_id: MedicalRecord id

    Returns:
        page number for given OCRPage

    """
    ocr_page_number = get_ocr_page_number_for_page_id(medical_record_id, ocr_page_id)
    return ocr_page_number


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
        start_page_number = get_ocr_page_number(start_ocr_page_id, medical_record_id)
        ocr_page = get_ocr_page_by_id(start_ocr_page_id, start_page_number)
        ocr_pages.append(ocr_page)
    else:
        start_page_number = get_ocr_page_number(start_ocr_page_id, medical_record_id)
        end_page_number = get_ocr_page_number(end_ocr_page_id, medical_record_id)
        for page_number in range(start_page_number, end_page_number + 1):
            ocr_page = get_ocr_page_by_page_number(page_number, medical_record_id)
            ocr_pages.append(ocr_page)

    return ocr_pages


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
