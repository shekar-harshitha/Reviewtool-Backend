# -*- coding: utf-8 -*-
"""v2.label.controller.py

This module handles the api layer for all label CRUD methods.
"""
from flask import Blueprint, Response, make_response
from flask_jwt_extended import jwt_required

import constants as const
from v2.label.constants import LABELS
from v2.label.schema import LabelMetaData, ListOfLabelMetaData
from v2.label.service import get_all_labels_meta_data, get_label_meta_data

label = Blueprint('label_v2', __name__)


@label.route("/", methods=[const.GET])
@jwt_required
def get_all_label_meta_data() -> Response:
    """
    Get all label name and description.
    ---
    get:
        tags:
            - Labels-v2
        description: Get label name and description.
        parameters: []
        requestBody: {}
        responses:
            "200":
                description: created encounter data
                content:
                    application/json:
                        schema: ListOfLabelMetaData
        security:
            - bearerAuth: []
    """
    response_schema = ListOfLabelMetaData()
    raw_labels = get_all_labels_meta_data()
    response_envelope = {LABELS: raw_labels}
    validated_request = response_schema.dump(response_envelope)
    return make_response(validated_request, 200)


@label.route("/<label_id>", methods=[const.GET])
@jwt_required
def get_label_meta_data_request(label_id: str) -> Response:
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
    response_schema = LabelMetaData()
    label_meta_data = get_label_meta_data(label_id)
    validated_request = response_schema.dump(label_meta_data)
    return make_response(validated_request, 200)
