import json
from datetime import datetime
from bson.objectid import ObjectId
from flask import jsonify, make_response
from flask_api import status
import constants as microservice_constants
import encounter.constants as app_constants
import encounter.models as models
from logger import EncounterLogger as logger


def initialize_encounter(request, patient_object_id):
    """
    This function will initialize the encounter with DOS number, patient
    object id and start_page.
    :param request: DOS_number, start_page_id
    :param patient_object_id: patient_object_id from patient collection
    :return: JSON
    """
    if not request.data:
        logger.error(app_constants.REQUEST_BODY_EMPTY[
                         microservice_constants.MESSAGE])
        return make_response(app_constants.REQUEST_BODY_EMPTY,
                             status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)
    try:
        dos_boundary = payload[app_constants.DOS_BOUNDARY_ID]
        start_page_id = payload[app_constants.START_PAGE_ID]
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: str(identifier)
            },
            status.HTTP_400_BAD_REQUEST
        )

    # check if patient_object_id is valid
    patient_collection_id = make_object_id(patient_object_id)
    if not patient_collection_id:
        return make_response(
            app_constants.INVALID_PATIENT_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    # check if patient entry exist
    is_patient_exist = check_patient_reference(patient_collection_id)
    if not is_patient_exist:
        logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )


def make_object_id(str_id):
    """
    This function converts string to an object id
    :param str_id: str to convert
    :return: object
    """
    try:
        object_id = ObjectId(str_id)
        return object_id
    except Exception as identifier:
        logger.error(identifier)
        return None


def check_patient_reference(patient_object_id):
    """
    This function will check whether patient collection have an entry against
    provided patient object id

    :param patient_object_id: patient collection object id
    :return: bool
    """

    is_patient = models.is_patient(
        {microservice_constants.MONGO_ID: patient_object_id}
    )
    return is_patient
