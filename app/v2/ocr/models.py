# -*- coding: utf-8 -*-
"""v2.ocr.models.py

This module perform data CRUD base operations for the pages collection.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List

from bson import ObjectId

import constants as const
from manage import microservice_db


@dataclass
class DAOAbstract:
    """Abstract for a DAO dataclass"""

    def as_dao_dic(self):
        """Generate a dict with _id removed if its set to -1 to store into the database"""
        encounter = asdict(self)
        if encounter[const.MONGO_ID] == -1:
            del encounter[const.MONGO_ID]
        return encounter


@dataclass
class OCRPageDAO(DAOAbstract):
    """OCR content of a medical_record"""
    _id: str
    medical_record_id: str
    content: str
    time_stamp: datetime = field(default_factory=datetime.now())


# noinspection PyPep8Naming
def generate_ocr_page_dao(
    content,
    medical_record_id=None,
    _id="-1",
    time_stamp=None,
    timeStamp=None,
    patientID=None
) -> OCRPageDAO:
    """Generate an instance of a LabelLocation data class"""
    medical_record_id = patientID if patientID else medical_record_id
    time_stamp = timeStamp if timeStamp else time_stamp
    return OCRPageDAO(
        _id=_id,
        medical_record_id=medical_record_id,
        content=content,
        time_stamp=time_stamp
    )


def get_medical_records_record_content(medical_record_id: str) -> List:
    """Get Record content for a given MedicalRecord"""
    try:
        _filter = {
            const.MONGO_ID: ObjectId(medical_record_id),
        }
        project = {
            const.RECORD_CONTENT_PAGE_ID_KEY: 1,
            const.RECORD_CONTENT_PAGE: 1
        }
        raw_record_content = microservice_db[const.PATIENT_COLLECTION].find_one(_filter, project)
        return raw_record_content[const.RECORD_CONTENT]
    except Exception as e:
        print(e)
        raise Exception(e)


def get_ocr_page_data_by_id(ocr_page_id: str) -> dict:
    """Get OCR data for Given OCRPageDAO id.

    Args:
        ocr_page_id: OCRPage id
    Returns:
        dict representation of an OCRPage
    """
    try:
        _filter = {const.MONGO_ID: ObjectId(ocr_page_id)}
        raw_ocr_page = microservice_db[const.PAGE_COLLECTION].find_one(_filter)
        return asdict(generate_ocr_page_dao(**raw_ocr_page))
    except Exception as e:
        print(e)
        raise Exception(e)


def get_ocr_page_data_by_page_number(page_number: int, medical_record_id: str) -> dict:
    """Get OCRPageDAO from medical record record content"""
    raw_record_content = get_medical_records_record_content(medical_record_id)
    for record in raw_record_content:
        if record[const.PAGE] == page_number:
            return get_ocr_page_data_by_id(record[const.PAGE_ID])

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
            if page[const.PAGE_ID] == ObjectId(ocr_page_id):
                return page[const.PAGE]

        raise Exception(f'ocr page id {ocr_page_id} was not found in {medical_record_id}')
    except Exception as e:
        print(e)
        raise Exception(e)
