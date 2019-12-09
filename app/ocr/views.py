import json
from datetime import datetime, timedelta
from bson.objectid import ObjectId
from flask import jsonify, make_response
from flask_api import status
from constants import *
from ocr.constants import *
from manage import app
import ocr.models as models
from logger import OCRLogger as logger


def add_ocr_patient_data(request, patient_id):
    """
    This function will verify and add patient's data provided by OCR

    :param patient_id: patient's collection object id
    :param request: pdfPages, handwrittenPercentage, unrecognizedPercentage
    :return: JSON
    """
    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    try:
        pdf_pages = payload[PDF_PAGES]
        handwritten_pages = payload[HANDWRITTEN_PERCENTAGE]
        unrecognized_pages = payload[UNRECOGNIZED_PERCENTAGE]
    except Exception as e:
        logger.error(str(e) + NOT_FOUND)
        return make_response(
            {ERROR: str(e) + NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    # check if the patient entry exist
    try:
        patient_object_id = ObjectId(patient_id)
    except Exception as e:
        logger.error("Invalid Patient ID provided.")
        return PATIENT_ATTRIBUTES_INVALID

    is_patient = check_patient_reference(patient_object_id)
    if not is_patient:
        logger.error("Invalid attribute: " + patient_id)
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_404_NOT_FOUND)

    # add patient's data
    add_ocr_patient = models.add_ocr_patient_data(
        {MONGO_ID: patient_object_id},
        {
            "$set": {
                PDF_PAGES: pdf_pages,
                HANDWRITTEN_PERCENTAGE: handwritten_pages,
                UNRECOGNIZED_PERCENTAGE: unrecognized_pages
            }
        },
        False,
        {MONGO_ID: 1}
    )
    if not add_ocr_patient:
        logger.error("Invalid attributes")
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_400_BAD_REQUEST)
    return jsonify(OCR_PATIENT_DATA_ADDED), status.HTTP_200_OK


def check_patient_reference(patient_id):
    """
    This function will check whether patient collection have an entry against
    provided patient object id

    :param patient_id: patient collection object id
    :return: bool
    """

    is_patient = models.is_patient(
        {MONGO_ID: patient_id}
    )
    if not is_patient:
        return False
    return True


def add_ocr_page(request, patient_id, page_number):
    """
    This function will verify and add patient's page data provided by OCR

    :param patient_id: patient's collection object id
    :param request: page properties to add
    :param page_number: page number to add
    :return: JSON
    """

    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    try:
        page_text = payload[PAGE_TEXT]
        unfound_words = payload[UNFOUND_WORDS]
        found_words = payload[FOUND_WORDS]
        total_words = payload[TOTAL_WORDS]
    except Exception as e:
        logger.error(str(e) + NOT_FOUND)
        return make_response(
            {ERROR: str(e) + NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    # check if the patient entry exist
    try:
        patient_object_id = ObjectId(patient_id)
    except Exception as e:
        logger.error("Invalid Patient ID provided.")
        return PATIENT_ATTRIBUTES_INVALID

    is_patient = check_patient_reference(patient_object_id)
    if not is_patient:
        logger.error("Invalid attribute: " + patient_id)
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_404_NOT_FOUND)

    # add page data to page collection if it doesn't exist already
    page_exist = check_page_entry(patient_object_id, page_number)
    if page_exist:
        logger.error("page already exist for page number: " + patient_id)
        return make_response(PAGE_ALREADY_EXIST,
                             status.HTTP_404_NOT_FOUND)
    else:
        page_object_id = add_page(datetime.now(), patient_object_id, page_text)
        if not page_object_id:
            logger.error("Invalid attributes")
            return make_response(PATIENT_ATTRIBUTES_INVALID,
                                 status.HTTP_400_BAD_REQUEST)

    # add patient object id in global metadata collection
    is_patient_updated = update_patient(patient_object_id, page_number,
                                        page_object_id,unfound_words,
                                        found_words, total_words)
    if not is_patient_updated:
        logger.error("Invalid attributes")
        return make_response(GLOBAL_UPDATE_FAILED, status.HTTP_400_BAD_REQUEST)

    return jsonify(OCR_PAGE_DATA_ADDED), status.HTTP_200_OK


def add_page(time_stamp, patient_id, page_text):
    """
    This function adds page data to page collection


    :param time_stamp: current data_time when the entry is added
    :param patient_id: this is the patient's collection object id
    :param page_text: content of page
    :return: page_id or false
    """
    page_object_id = models.add_page_data(
        {
            TIME_STAMP: time_stamp,
            PATIENT_ID: patient_id,
            CONTENT: page_text
        }
    )
    if not page_object_id:
        return False
    return page_object_id


def update_patient(patient_object_id, page_number, page_object_id,
                   unfound_words, found_words, total_words):
    """
    This function updates patient record content with ocr page data if no data
    is already there

    :param patient_object_id: this is the local metadata object id
    :param page_number: page number for the content
    :param page_object_id: page collection's object id for page content
    :param unfound_words: number of unfounded words in a page
    :param found_words: number of founded words in a page
    :param total_words: total number of words in a page
    :return: bool
    """
    is_patient_updated = models.update_patient(
        {MONGO_ID: patient_object_id},
        {
            '$push': {
                PATIENT_RECORD_LIST:
                    {
                        PAGE: page_number,
                        PAGE_ID: page_object_id,
                        UNFOUND_WORDS: unfound_words,
                        FOUND_WORDS: found_words,
                        TOTAL_WORDS: total_words
                    }
            }}
    )
    if not is_patient_updated:
        return False
    return True


def check_page_entry(patient_object_id, page_number):
    """
    This will get the current page id for the given page number
    :param patient_object_id: patient's collection object id
    :param page_number: updated page number
    :return: bool
    """
    pipeline = [
        {AGGREGATE_UNWIND: AGGREGATE_RECORD_CONTENT},
        {AGGREGATE_MATCH: {MONGO_ID: patient_object_id,
                    RECORD_CONTENT_PAGE: page_number}},
        {AGGREGATE_COUNT: COUNT}
    ]

    page_entry_exist = models.page_entry_exist(pipeline)
    if not page_entry_exist:
        return False
    return True
