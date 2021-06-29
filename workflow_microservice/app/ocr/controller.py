# -*- coding: utf-8 -*-
"""app.ocr.controller.py

This module handles the api layer for all OCR CRUD methods.
"""
from flask import Blueprint, Response, request, make_response
from flask_jwt_extended import jwt_required
from logger import BaseLogger
import constants as const
from app.ocr.constants import PAGES
from app.ocr.schema import (
    APIAddOCRPageRequestSchema,
    APIAddOCRPageResponseSchema,
    APIGetOCRPagesResponse,
)
from app.ocr.service import (
    create_ocr_page,
    get_ocr_page_by_id,
    get_ocr_pages_for_encounter_id, get_ocr_page_by_medical_record_id,
)
from app.controller import controller_wrapper

logger = BaseLogger('OCR Controller')
ocr = Blueprint('ocr_v2', __name__)


@ocr.route("/", methods=[const.POST])
@jwt_required
@controller_wrapper(logger=logger, msg='Save OCR Page', details=['page_number', 'medical_record_id'])
def add_ocr_page() -> Response:
    """
    Add an OCRPage object to the database.
    ---
    post:
        tags:
            - OCR Pages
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


@ocr.route("/<ocr_page_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get OCR Page by Id', details=['ocr_page_id'])
def get_ocr_page_by_id_request(ocr_page_id: str) -> Response:
    """
    Get an OCRPage by OCRPage ID.
    ---
    get:
        tags:
            - OCR Pages
        description: List of OCR page by Page Id.
        parameters:
            - name: ocr_page_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: list of OCRPages
                content:
                    application/json:
                        schema: APIGetOCRPagesResponse
        security:
            - bearerAuth: []
    """
    response_schema = APIGetOCRPagesResponse()
    response_dict = get_ocr_page_by_id(ocr_page_id, True)
    response_envelope = {PAGES: [response_dict]}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@ocr.route("/encounter/<encounter_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger, msg='Get OCR Pages By Encounter Id', details=['encounter_id'])
def get_ocr_page_by_encounter_id_request(encounter_id: str) -> Response:
    """
    Get an OCRPage by an Encounter ID.
    ---
    get:
        tags:
            - OCR Pages
        description: Get a List of OCRPages by Encounter Id
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIAddOCRPageResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APIGetOCRPagesResponse()
    response_dict = get_ocr_pages_for_encounter_id(encounter_id)
    response_envelope = {PAGES: response_dict}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@ocr.route("/medical-record/<medical_record_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger, msg='Get OCR Pages by Medical Record Id', details=['medical_record_id'])
def get_ocr_page_by_medical_record_id_request(medical_record_id: str) -> Response:
    """
    Get an OCRPage by its ID.
    ---
    get:
        tags:
            - OCR Pages
        description: Create an OCR page and add to the id to a Medical Record.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIAddOCRPageResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APIGetOCRPagesResponse()
    response_dict = get_ocr_page_by_medical_record_id(medical_record_id)
    response_envelope = {PAGES: response_dict}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)
