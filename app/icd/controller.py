"""
This script contains the route for ICD related APIs
"""

from flask import request, Blueprint
from flask_jwt_extended import jwt_required

from icd.views import add_icd_codes, get_icd_codes, delete_icd_code, update_icd_code
from icd.views import update_icd_code_status_view, get_hcc_and_rxhcc_view
import constants as microservice_constants
import icd.constants as app_constants

icd = Blueprint(app_constants.BLUEPRINT_NAME, __name__)


@icd.route("/add/<encounter_id>", methods=[microservice_constants.POST])
@jwt_required
def add_icd(encounter_id):
    """
    This method adds an ICD code object in the specified encounter object
    :param encounter_id: value for objectId of encounter_id
    :return: json, status_code
    """
    return add_icd_codes(encounter_id, request)


@icd.route("/get/<encounter_id>", methods=[microservice_constants.GET])
@jwt_required
def get_icd(encounter_id):
    """
    This endpoint retrieves all the ICD codes for the given encounter_id
    :param encounter_id: value for objectId of encounter_id
    :return json, status_code
    """
    return get_icd_codes(encounter_id)


@icd.route("/delete/<encounter_id>/<icd_code_object_id>", methods=[microservice_constants.DELETE])
@jwt_required
def delete_icd(encounter_id, icd_code_object_id):
    """
    This endpoint deletes the specified ICD object from the specified encounter object
    :param encounter_id:
    :param icd_code_object_id:
    :return: json, status_code
    """
    return delete_icd_code(encounter_id, icd_code_object_id, request)


@icd.route("/update/<encounter_id>/<icd_code_object_id>", methods=[microservice_constants.PUT])
@jwt_required
def update_icd(encounter_id, icd_code_object_id):
    """
    This endpoint update the specified ICD object from the specified encounter object
    :param encounter_id:
    :param icd_code_object_id:
    :return: json, status_code
    """
    return update_icd_code(encounter_id, icd_code_object_id, request)

# UPDATE ICD CODE STATUS
@icd.route("/update-status/<encounter_id>/<icd_object_id>", methods=[microservice_constants.PATCH])
@jwt_required
def update_icd_code_status(encounter_id, icd_object_id):
    """
    API Call to update icd code status for specific encounter and icd id
    """
    
    return update_icd_code_status_view(request, encounter_id, icd_object_id)


# GET HCC AND RXHCC AGAINST AN ICD CODE AND DOS
@icd.route("/get-categories", methods=[microservice_constants.GET])
@jwt_required
def get_hcc_and_rxhcc():
    """
    API Call to get hcc and rxhcc against provided icd code and dos.
    """
    return get_hcc_and_rxhcc_view(request)
