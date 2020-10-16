# -*- coding: utf-8 -*-
"""v2.label.controller.py

This module handles the api layer for all label CRUD methods.
"""
from flask import Blueprint, Response, request, make_response
from flask_jwt_extended import jwt_required

import constants as const
from v2.label.schema import LabelMetaData
from v2.label.service import get_label_meta_data

label = Blueprint('label_v2', __name__)


@label.route("/<label_id>", methods=[const.GET])
# @jwt_required
def get_label_data(label_id: str) -> Response:
    """
    Get label name and description.
    ---
    get:
        tags:
            - Labels-v2
        description: Get label name and description. 
        parameters:
            - name: label_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: created encounter data
                content:
                    application/json:
                        schema: LabelMetaData
        security:
            - bearerAuth: []
    """
    label_meta_data = get_label_meta_data(label_id)
    response_schema = LabelMetaData()
    validated_request = response_schema.dump(label_meta_data)
    return make_response(validated_request, 200)
