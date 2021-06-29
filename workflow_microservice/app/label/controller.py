# -*- coding: utf-8 -*-
"""app.label.controller.py

This module handles the api layer for all label CRUD methods.
"""
from flask import Blueprint, Response, make_response
from flask_jwt_extended import jwt_required

from app.controller import controller_wrapper
from logger import BaseLogger
import constants as const
from app.label.constants import LABELS
from app.label.schema import LabelMetaData, ListOfLabelMetaData
from app.label.service import get_all_labels_meta_data, get_label_meta_data

label = Blueprint('label_v2', __name__)

logger = BaseLogger('Label Controller')


@label.route("/", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get All Label Metadata')
def get_all_label_meta_data() -> Response:
    """
    Get all label name and description.
    ---
    get:
        tags:
            - Labels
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
@controller_wrapper(logger=logger, msg='Get Label Metadata by Id', details=['label_id'])
def get_label_meta_data_request(label_id: str) -> Response:
    """
    Get label name and description.
    ---
    get:
        tags:
            - Labels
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
