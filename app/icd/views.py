"""
This view is for ICD related APIs
"""

import json
from flask_api import status
from flask import make_response
from bson import ObjectId

import icd.constants as app_constants
import icd.models as models
import constants as microservice_constants
from logger import ICDLogger as logger


def payload_validation(payload):
    """
    This method validates the presence of icd in payload
    :param payload: dict contains the request data
    :return: bool
    """
    try:
        if app_constants.CONFIDENCE not in payload:
            payload[app_constants.CONFIDENCE] = 95
        if payload[app_constants.ICD]:
            return True
    except Exception as identifier:
        logger.error(str(identifier))

    return False


def object_id_validation(object_id):
    """
    This method validates the object_id passed is a valid object_id
    :param object_id: value for ObjectID of encounter_id
    :return: bool
    """
    try:
        ObjectId(object_id)
    except Exception as identifier:
        logger.error(str(identifier))
        return False
    return True


def check_add_icd_request_error(encounter_id, payload):
    """
    This method receives the request data and encounter_id, and validates them via the used methods
    :param encounter_id: value for objectId of encounter_id
    :param payload: dict contains the request data
    :return: bool and api response
    """

    if not object_id_validation(encounter_id):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_ENCOUNTER_ID
            }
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


def add_icd_code_create_response(payload, encounter_id):
    """
    This method receives the request data and encounter_id to put into db
    and returns the appropriate response
    :param payload: dict contains the request data
    :param encounter_id: value for objectId of encounter_id
    :return: json and status_code
    """

    payload[microservice_constants.MONGO_ID] = ObjectId()

    update_response = models.add_icd_code(ObjectId(encounter_id), payload)

    if update_response == microservice_constants.ONE:
        return make_response(
            {
                microservice_constants.MESSAGE: app_constants.ICD_CODE_ADDED,
                microservice_constants.ICD_ID: str(payload[microservice_constants.MONGO_ID])
            }
        ), status.HTTP_200_OK

    if update_response == microservice_constants.TWO:
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.NOT_EXIST_ENCOUNTER_ID
            }
        ), status.HTTP_400_BAD_REQUEST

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
    :return: json and status_code
    """

    try:
        payload, api_response = make_request_data_json(request)
        if payload:
            request_true, api_response = check_add_icd_request_error(encounter_id, payload)
            if request_true:
                api_response = add_icd_code_create_response(payload, encounter_id)

        return api_response
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INTERNAL_ERROR
            }
        ), status.HTTP_500_INTERNAL_SERVER_ERROR


def check_get_icd_request_error(encounter_id):
    """
    This method receives the encounter_id  and validates them via the used methods
    :param encounter_id: value for objectId of encounter_id
    :return: bool, json and status_code
    """
    if not object_id_validation(encounter_id):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_ENCOUNTER_ID
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response

    if not models.encounter_id_exists(ObjectId(encounter_id)):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.NOT_EXIST_ENCOUNTER_ID
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response

    return True, None


def get_icd_codes(encounter_id):
    """
    This method returns all the ICD code objects for a given encounter_id
    :param encounter_id: value for objectId of encounter_id
    :return: json and status_code
    """
    try:
        request_true, api_response = check_get_icd_request_error(encounter_id)
        if request_true:
            icd_codes = models.get_icd_codes(ObjectId(encounter_id))
            return make_response(
                {
                    microservice_constants.MESSAGE: app_constants.ICD_CODES_GET_SUCCESS,
                    microservice_constants.ENCOUNTER_ID: encounter_id,
                    app_constants.ICDS: icd_codes

                }
            ), status.HTTP_200_OK
        return api_response
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INTERNAL_ERROR
            }
        ), status.HTTP_500_INTERNAL_SERVER_ERROR


def check_delete_icd_request_error(encounter_object_id, icd_code_object_id):
    """
    This method receives the encounter_id, icd_id  and validates them via the used methods
    :param encounter_object_id: str value for ObjectID of encounter
    :param icd_code_object_id: str value for ObjectID of icd
    :return: bool and api response
    """
    if not object_id_validation(encounter_object_id):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_ENCOUNTER_ID
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response

    if not object_id_validation(icd_code_object_id):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_ICD_ID
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response

    if not models.encounter_id_exists(ObjectId(encounter_object_id)):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.NOT_EXIST_ENCOUNTER_ID
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response

    if not models.icd_id_exists(ObjectId(encounter_object_id), ObjectId(icd_code_object_id)):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.NOT_EXIST_ICD_ID
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, api_response

    return True, None


def delete_icd_code(encounter_object_id, icd_code_object_id):
    """
    This method deletes the icd code object for the icd_code_object_id
    in the encounter object specified by the
    encounter_object_id
    :param encounter_object_id: str value for ObjectID of encounter
    :param icd_code_object_id: str value for ObjectID of icd
    :return: json and status_code
    """

    try:
        request_true, api_response = check_delete_icd_request_error(encounter_object_id,
                                                                    icd_code_object_id)
        if request_true:
            deletion_success = models.soft_delete_icd_code(ObjectId(encounter_object_id),
                                                           ObjectId(icd_code_object_id))
            if not deletion_success:
                return make_response(
                    {
                        microservice_constants.MESSAGE: app_constants.UNABLE_TO_DELETE_ICD_CODE
                    }
                ), status.HTTP_500_INTERNAL_SERVER_ERROR

            return make_response(
                {
                    microservice_constants.MESSAGE: app_constants.ICD_CODE_DELETED
                }
            ), status.HTTP_200_OK
        return api_response
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INTERNAL_ERROR
            }
        ), status.HTTP_500_INTERNAL_SERVER_ERROR
