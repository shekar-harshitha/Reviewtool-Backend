# -*- coding: utf-8 -*-
"""app.icd_model_mapping.controller.py

This module handles the api layer for all ICD Model Mapping CRUD methods.
"""
from flask import Blueprint, Response, make_response, request
from flask_jwt_extended import jwt_required

from app.controller import controller_wrapper
from logger import BaseLogger
import constants as const
from app.icd_model_mapping.constants import MODEL_MAPPING_V2
from app.icd_model_mapping.schema import ICDLabelRequest, ICDSingleLabelResponse
from app.icd_model_mapping.service import get_icd_label_meta_data

icd_label = Blueprint(MODEL_MAPPING_V2, __name__)

logger = BaseLogger('ICD Model Mapping Controller')


@icd_label.route("/", methods=[const.GET])
@jwt_required
@controller_wrapper(
    logger=logger,
    msg='Get ICD Label Metadata',
    details=['plan', 'year', '_id', 'icd_code', 'description']
)
def get_icd_label_meta_data_request() -> Response:
    """
    Get ICD label by year and id, icd_code or description.
    ---
    get:
        tags:
            - ICD_Labels
        description: Get ICD label by year and id, icd_cod or description..
        parameters:
            - name: plan
              in: query
            - name: year
              in: query
              required: true
            - name: Id
              in: query
            - name: icd_code
              in: query
            - name: description
              in: query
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
    validated_request = request_schema.load(request.values)
    label_meta_data = get_icd_label_meta_data(**validated_request)
    validated_response = response_schema.dump(label_meta_data)
    return make_response(validated_response, 200)
