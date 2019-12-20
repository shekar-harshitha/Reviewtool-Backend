"""
This view is for ICD related APIs
"""

import json
from flask_api import status
from flask import make_response
from bson import ObjectId

from icd.models import add_icd_code
import constants as microservice_constants


import icd.constants as app_constants
from logger import ICDLogger as logger


def payload_validation(payload):
    """
    This method validates the presence of confidence and icd in payload
    :param payload: dict contains the request data
    :return: bool
    """
    try:
        if payload[app_constants.ICD] and payload[app_constants.CONFIDENCE]:
            return True
    except Exception as identifier:
        logger.error(str(identifier))

    return False


def object_id_validation(object_id):
    """
    This method validates the object_id passed is a valid object_id
    :param object_id: value for objectId of encounter_id
    :return: bool
    """
    try:
        ObjectId(object_id)
    except Exception as identifier:
        logger.error(str(identifier))
        return False
    return True


def check_request_error(encounter_id, payload):
    """
    This method receives the request data and encounter_id, and validates them via the used methods
    :param encounter_id: value for objectId of encounter_id
    :param payload: dict contains the request data
    :return: bool and api response
    """

    if not object_id_validation(encounter_id):
        api_response = make_response(
            microservice_constants.INVALID_OBJECT_ID
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response

    if not payload_validation(payload):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_ATTRIBUTES
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response

    return True, None


def make_request_data_json(request):
    """
    This method receives the request and loads the json
    :param request: flask request
    :return: dict
    """

    try:
        return json.loads(request.data), None
    except Exception as identifier:
        logger.error(str(identifier))
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.REQUEST_DATA_INVALID
            }
        ), status.HTTP_400_BAD_REQUEST
        return None, api_response


def create_response(payload, encounter_id):
    """
    This method receives the request data and encounter_id to put into db
    and returns the appropriate response
    :param payload: dict contains the request data
    :param encounter_id: value for objectId of encounter_id
    :return: API Response
    """

    payload[microservice_constants.MONGO_ID] = ObjectId()

    update_response = add_icd_code(ObjectId(encounter_id), payload)

    if update_response == microservice_constants.ONE:
        return make_response(
            {
                microservice_constants.MESSAGE: app_constants.ICD_CODE_ADDED,
                app_constants.ICD_CODE_ID: str(payload[microservice_constants.MONGO_ID])
            }
        ), status.HTTP_200_OK

    elif update_response == microservice_constants.TWO:
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_ENCOUNTER_ID
            }
        ), status.HTTP_400_BAD_REQUEST

    else:
        return make_response(
            {
                microservice_constants.MESSAGE: app_constants.UNABLE_TO_ADD_ICD
            }
        ), status.HTTP_500_INTERNAL_SERVER_ERROR


def add_icd_codes(encounter_id, request):
    """
    This API appends the ICD code object sent in the request to the
    ICD array in the encounter collection
    :param encounter_id: value for objectId of encounter_id
    :param request: flask request object
    :return: json, status_code
    """

    try:
        payload, api_response = make_request_data_json(request)
        if payload:
            request_error, api_response = check_request_error(encounter_id, payload)
            if request_error:
                api_response = create_response(payload, encounter_id)

        return api_response
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INTERNAL_ERROR
            }
        ), status.HTTP_500_INTERNAL_SERVER_ERROR
