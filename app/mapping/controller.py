"""
This script contains the route for model mapping related APIs
"""

from flask import request, Blueprint, jsonify
from flask_jwt_extended import jwt_required

import flask
import constants as microservice_constants
import mapping.constants as app_constants
from mapping.views import get_mapping, add_model_mapping_excel, get_mapping_icd

mapping = Blueprint(app_constants.BLUEPRINT_NAME, __name__)


@mapping.route("/get_icd_values/<year>/<model>/<icd>", methods=[microservice_constants.GET])
@jwt_required
def get_icd_values(model, year, icd):
    """
    This method adds an ICD code object in the specified encounter object
    :param year: value for model attribute of mapping object
    :param model: value for year attribute of mapping object
    :param model: value for icd to match within mapping object
    :return: json, status_code
    """
    return get_mapping_icd(model, year, icd)


@mapping.route("/get_icds/<year>/<model>", methods=[microservice_constants.GET])
@jwt_required
def get_icd(model, year):
    """
    This method adds an ICD code object in the specified encounter object
    :param year: value for model attribute of mapping object
    :param model: value for year attribute of mapping object
    :return: json, status_code
    """
    return get_mapping(model, year)


@mapping.route('/add_mapping', methods=[microservice_constants.GET, microservice_constants.POST])
# comment out for testing 
# @jwt_required
def add_mapping():
    """
    This method adds an mapping object in the modelMappings collection
    :param request: files, model_type, Year, valid_from, valid_to
    :return:
    """
    print(request.__dict__.items())

    req = request.form
    print(req)

    # Get individual form values based on the name attribute
    model_type = request.form.get("model_type")
    print("model_type: "+ model_type)

    year = request.form.get("year")
    print("year: "+ year)

    valid_from = request.form.get("valid_from")
    print("valid_from: "+ valid_from)

    valid_until = request.form.get("valid_until")
    print("valid_until: "+ valid_until)

    file_name = request.form.get("file")
    print("file_name: ")
    print(file_name)

    content_length = request.content_length
    print(f"Content length: {content_length}")

    content_type = request.content_type
    print(f"Content type: {content_type}")

    mimetype = request.mimetype
    print("mimetype: ")
    print(mimetype)

    file = request.files
    print("file: ")
    print(file)

    response = jsonify(add_model_mapping_excel(request))
    response.headers.add('Access-Control-Allow-Origin','*')
    return response
