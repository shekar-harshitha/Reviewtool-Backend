import datetime
import json
from flask import jsonify, make_response
from flask_api import status
from bson.objectid import ObjectId
from constants import *
import encounter.constants as encounter_const
from encounter.models import *
from ocr.views import check_patient_reference
from logger import EncounterLogger as logger


def get_patient_encounters(patient_id):
    """
    This function checks if the document exists in globalmetadata collection with the spec,
    it updates the upload date and patient count; else it inserts a new record
    :param: request body
    :return: globalmetadata collection object ID
    """
    if not patient_id or patient_id == "":
        logger.error(encounter_const.LOGGER_PATIENT_ID_NOT_FOUND)
        return make_response(PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND)

    try:
        patient_object_id = ObjectId(patient_id)
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(INVALID_OBJECT_ID, status.HTTP_400_BAD_REQUEST)

    patient = get_patient_information(patient_object_id)
    if not patient:
        logger.error(encounter_const.LOGGER_PATIENT_ID_NOT_FOUND)
        return make_response(encounter_const.PATIENT_ID_NOT_FOUND,
                             status.HTTP_404_NOT_FOUND)

    encounters = get_encounters(patient_object_id, patient)

    resp = encounters
    logger.info('successfully retrieved patient encounters')
    return jsonify(resp), status.HTTP_200_OK
