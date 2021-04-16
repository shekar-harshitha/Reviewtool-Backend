# -*- coding: utf-8 -*-
"""app.medical_record_status.controller.py

This module handles the api layer for all batch CRUD methods.
"""
from flask import request, Blueprint, Response, make_response
from flask_jwt_extended import jwt_required

import constants as const
from manage import admin_required
from app.medical_record_status.schema import APIUpdateMedicalRecordStatusRequestSchema, \
    APIUpdateMedicalRecordStatusResponseSchema, StateHistoriesResponseSchema
from app.medical_record_status.service import (
    update_medical_record_status_by_id, get_medical_record_status_by_id, get_state_history_of_medical_record
)
from app.medical_record.service import (
    update_medical_record_by_id
)
from app.medical_record_status.constants import MEDICAL_RECORD_STATUS_V2, STATE_HISTORY

medical_record_status = Blueprint(MEDICAL_RECORD_STATUS_V2, __name__)


@medical_record_status.route("/<workflow_status_id>", methods=[const.PUT])
@jwt_required
def update_medical_record_status_request(workflow_status_id) -> Response:
    """
    Update Status for Medical Record
    ---
    put:
        tags:
            - Medical Record Status
        description: Update Status for a Medical Record.
        parameters:
            - name: workflow_status_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateMedicalRecordStatusRequestSchema
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIUpdateMedicalRecordStatusResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIUpdateMedicalRecordStatusRequestSchema()
    response_schema = APIUpdateMedicalRecordStatusResponseSchema()
    validated_request = request_schema.load(request.json)
    # change key name from ocr_failure to details
    validated_request['details'] = validated_request.get('ocr_failure')
    validated_request.pop('ocr_failure', None)
    response_dict = update_medical_record_status_by_id(
        work_flow_id=workflow_status_id,
        **validated_request
    )
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@medical_record_status.route("/get-history/<medical_record_id>", methods=[const.GET])
@jwt_required
def get_medical_record_state_history(medical_record_id) -> Response:
    """
    Get State History for Medical Record
    ---
    get:
        tags:
            - Medical Record Status
        description: Get State History for a Medical Record.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: state history list
                content:
                    application/json:
                        schema: StateHistoriesResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = StateHistoriesResponseSchema()
    response_list = get_state_history_of_medical_record(medical_record_id)
    response_envelope = {STATE_HISTORY: response_list}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)
