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
    This method validates the presence of payload, confidence and icd
    :param payload: json object from request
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
        logger.error(str(identifier) + app_constants.INVALID_OBJECT_ID)
        return False
    return True


def request_data_validation(payload):
    """
    This method checks if the request_data is empty
    :param payload: json object from request
    :return: bool
    """
    if not payload:
        logger.error(app_constants.REQUEST_BODY_EMPTY)
        return False
    return True


def check_request_error(encounter_id, payload):
    """
    This method receives the request_data and encounter_id, and validates them via the used methods
    :param encounter_id: value for objectId of encounter_id
    :param payload: json object from request
    :return: Error or None
    """
    if not request_data_validation(payload):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: app_constants.REQUEST_BODY_EMPTY
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response

    if not object_id_validation(encounter_id):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: app_constants.INVALID_OBJECT_ID
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response

    if not payload_validation(payload):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: app_constants.ATTRIBUTES_INVALID
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response
    else:
        return True, None


def make_request_data_json(request):
    """
    This method receives the request and converts request data into json
    :param request: flask request
    :return: JSON
    """

    try:
        return json.loads(request.data), None
    except Exception as identifier:
        logger.error(str(identifier))
        api_response = make_response(
            {
                microservice_constants.MESSAGE: "aaa"
            }
        ), status.HTTP_400_BAD_REQUEST
        return None, api_response


def add_icd(encounter_id, request):
    """
    This API appends the ICD code object sent in the request to the ICD array in the encounter collection
    :param encounter_id:
    :param request:
    :return: json, status_code
    """

    payload, api_response = make_request_data_json(request)
    if payload:
        request_error, api_response = check_request_error(encounter_id, payload)
        if request_error:

            payload[microservice_constants.MONGO_ID] = ObjectId()

            add_success = add_icd_code(ObjectId(encounter_id), payload)

            if not add_success:
                return make_response(
                    {
                        microservice_constants.MESSAGE: app_constants.UNABLE_TO_ADD_ICD
                    }
                ), status.HTTP_500_INTERNAL_SERVER_ERROR

            return make_response(
                {
                    microservice_constants.MESSAGE: app_constants.ICD_CODE_ADDED,
                    app_constants.ICD_CODE_ID: str(payload[microservice_constants.MONGO_ID])
                }
            ), status.HTTP_200_OK

    return api_response
