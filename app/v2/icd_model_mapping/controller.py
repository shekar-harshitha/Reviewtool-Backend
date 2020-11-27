# -*- coding: utf-8 -*-
"""v2.icd_model_mapping.controller.py

This module handles the api layer for all ICD Model Mapping CRUD methods.
"""
from flask import Blueprint, Response, make_response, request
from flask_jwt_extended import jwt_required

import constants as const
from v2.icd_model_mapping.constants import MODEL_MAPPING_V2
from v2.icd_model_mapping.schema import ICDLabelRequest, ICDSingleLabelResponse
from v2.icd_model_mapping.service import get_icd_label_meta_data

icd_label = Blueprint(MODEL_MAPPING_V2, __name__)


@icd_label.route("/", methods=[const.GET])
@jwt_required
def get_icd_label_meta_data_request() -> Response:
    """
    Get ICD label by year and id, icd_code or description.
    ---
    get:
        tags:
            - ICD_Labels-v2
        description: Get ICD label by year and id, icd_cod or description..
        requestBody:
            content:
                application/json:
                    schema: ICDLabelRequest
        responses:
            "200":
                description: created encounter data
                content:
                    application/json:
                        schema: ICDSingleLabelResponse
        security:
            - bearerAuth: []
    """
    request_schema = ICDLabelRequest()
    response_schema = ICDSingleLabelResponse()
    validated_request = request_schema.load(request.json)
    label_meta_data = get_icd_label_meta_data(**validated_request)
    validated_response = response_schema.dump(label_meta_data)
    return make_response(validated_response, 200)
