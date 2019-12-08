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
    return jsonify(OCR_PATIENT_DATA_ADDED),status.HTTP_200_OK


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
