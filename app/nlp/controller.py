from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as microservice_constants
import nlp.views as views
from nlp.views import add_nlp_data, mock_invoke_npl_service, mock_ping_service

nlp = Blueprint("nlp", __name__)


@nlp.route("/nlp-data/<patient_id>/", methods=[microservice_constants.PUT])
def add_page(patient_id):
    """
    This API will save the nlp data in pateint collection
    :param patient_id: patient object id
    :return: JSON
    """
    return add_nlp_data(request, patient_id)


#INVOKE NLP API
@nlp.route("/invoke-nlp/<patient_object_id>", methods=[microservice_constants.PUT])
# @jwt_required
def invoke_nlp_api(patient_object_id):
    """
    This method produces the message to kinesis status stream based on recieved data
    :param patient_object_id: value for objectId of patient_object_id
    :return: json, status_code
    """
    return views.invoke_nlp_api_view(request, patient_object_id)


@nlp.route("/mock-invoke-nlp/<patient_id>", methods=[microservice_constants.PUT])
def mock_invoke_dates_service(patient_id):
    """
    This API will invoke save nlp api
    :param patient_id: patient object id
    :return: JSON
    """
    return mock_invoke_npl_service(request, patient_id, 1)


@nlp.route("/mock-invoke-nlp-code/<patient_id>", methods=[microservice_constants.PUT])
def mock_invoke_codes_service(patient_id):
    """
    This API will invoke save nlp api
    :param patient_id: patient object id
    :return: JSON
    """
    return mock_invoke_npl_service(request, patient_id, 2)


@nlp.route("/mock-ping", methods=[microservice_constants.GET])
def mock_ping():
    """
    This API will check if server is running
    :return: JSON
    """
    return mock_ping_service()
