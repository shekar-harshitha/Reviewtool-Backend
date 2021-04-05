# -*- coding: utf-8 -*-
"""app.medical_record_status.controller.py

This module handles the api layer for all batch CRUD methods.
"""
from flask import request, Blueprint, Response, make_response
from flask_jwt_extended import jwt_required

import constants as const
from manage import admin_required
from app.medical_record_status.schema import APIUpdateMedicalRecordStatusRequestSchema, \
    APIUpdateMedicalRecordStatusResponseSchema
from app.medical_record_status.service import (
    update_medical_record_status_by_id
)
from app.medical_record.service import (
    update_medical_record_by_id
)
from app.medical_record_status.constants import MEDICAL_RECORD_STATUS_V2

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
    response_dict = update_medical_record_status_by_id(
        work_flow_id=workflow_status_id,
        **validated_request
    )
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)
