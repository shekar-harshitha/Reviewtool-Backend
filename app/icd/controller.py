"""
This script contains the route for ICD related APIs
"""

from flask import request, Blueprint
from flask_jwt_extended import jwt_required

from icd.views import add_icd_codes, get_icd_codes, delete_icd_code, update_icd_code_status_view
import constants as microservice_constants
import icd.constants as app_constants

icd = Blueprint(app_constants.BLUEPRINT_NAME, __name__)


@jwt_required
@icd.route("/add/<encounter_id>", methods=[microservice_constants.POST])
def add_icd(encounter_id):
    """
    This method adds an ICD code object in the specified encounter object
    :param encounter_id: value for objectId of encounter_id
    :return: json, status_code
    """
    return add_icd_codes(encounter_id, request)


@jwt_required
@icd.route("/encounter/<encounter_id>", methods=[microservice_constants.GET])
def get_icd(encounter_id):
    """
    This endpoint retrieves all the ICD codes for the given encounter_id
    :param encounter_id: value for objectId of encounter_id
    :return json, status_code
    """
    return get_icd_codes(encounter_id)


@jwt_required
@icd.route("/delete/<encounter_id>/<icd_code_object_id>", methods=[microservice_constants.DELETE])
def delete_icd(encounter_id, icd_code_object_id):
    """
    This endpoint deletes the specified ICD object from the specified encounter object
    :param encounter_id:
    :param icd_code_object_id:
    :return: json, status_code
    """
    return delete_icd_code(encounter_id, icd_code_object_id)


#UPDATE ICD CODE STATUS
@icd.route("/update-status/<encounter_id>/<icd_object_id>", methods=[microservice_constants.PATCH])
@jwt_required
def update_icd_code_status(encounter_id, icd_object_id):
    """
    API Call to update icd code status for specific encounter and icd id
    """
    
    return update_icd_code_status_view(request, encounter_id, icd_object_id)