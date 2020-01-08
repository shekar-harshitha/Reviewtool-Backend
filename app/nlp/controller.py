from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as microservice_constants
import nlp.constants as app_constants
from nlp.views import add_nlp_data, invoke_nlp_api_view, mock_invoke_npl_service, mock_ping_service

import json
from logger import NLPLogger as logger

nlp = Blueprint("nlp", __name__)


@nlp.route("/nlp-data/<patient_id>/", methods=[microservice_constants.PUT])
def add_page(patient_id):
    """
    This API will save the nlp data in pateint collection
    :param patient_id: patient object id
    :return: JSON
    """
    return add_nlp_data(request, patient_id)


# INVOKE NLP API
@nlp.route("/invoke-nlp/<patient_object_id>", methods=[microservice_constants.PUT])
@jwt_required
def invoke_nlp_api(patient_object_id):
    """
    This method produces the message to kinesis status stream based on recieved data
    :param patient_object_id: value for objectId of patient_object_id
    :return: json, status_code
    """
    payload = json.loads(request.data)

    logger.info("Data Payload: " + str(payload))
    return invoke_nlp_api_view(request, patient_object_id)


@nlp.route("/mock-invoke-nlp-dates/<patient_id>", methods=[microservice_constants.PUT])
def mock_invoke_dates_service(patient_id):
    """
    This API will invoke save nlp api method
    :param patient_id: patient object id
    :return: JSON
    """
    return mock_invoke_npl_service(patient_id, 1)

    # return make_response(
    #     {
    #         microservice_constants.MESSAGE: "Save NLP called successfully"
    #     }
    # ), status.HTTP_200_OK


@nlp.route("/mock-invoke-nlp-codes/<patient_id>", methods=[microservice_constants.PUT])
def mock_invoke_codes_service(patient_id):
    """
    This API will invoke save nlp api method
    :param patient_id: patient object id
    :return: JSON
    """
    return mock_invoke_npl_service(patient_id, 2)

    # return make_response(
    #     {
    #         microservice_constants.MESSAGE: "Save NLP called successfully"
    #     }
    # ), status.HTTP_200_OK


@nlp.route("/mock-ping", methods=[microservice_constants.GET])
def mock_ping():
    """
    This API will check if server is running
    :return: JSON
    """
    return mock_ping_service()
