# -*- coding: utf-8 -*-
"""v2.ocr.controller.py

This module handles the api layer for all OCR CRUD methods.
"""
from flask import Blueprint, Response, request, make_response
from flask_jwt_extended import jwt_required

import constants as const
from v2.ocr.schema import APIAddOCRPageRequestSchema, APIAddOCRPageResponseSchema
from v2.ocr.service import create_ocr_page

ocr = Blueprint('ocr_v2', __name__)


@ocr.route("/", methods=[const.POST])
@jwt_required
def add_ocr_page() -> Response:
    """
    Add an OCRPage object to the database.
    ---
    post:
        tags:
            - OCR Pages-v2
        description: Create an OCR page and add to the id to a Medical Record.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APIAddOCRPageRequestSchema
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIAddOCRPageResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIAddOCRPageRequestSchema()
    response_schema = APIAddOCRPageResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = create_ocr_page(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)
