# -*- coding: utf-8 -*-
"""v2.reporting.controller.py

This module handles the api layer for all batch CRUD methods.
"""
from flask import Blueprint, Response, make_response, request
from flask_jwt_extended import jwt_required

import constants as const
from v2.reporting.constants import REPORTING_V2, REPORT
from v2.reporting.schema import (
    APISaveReportEntryRequest,
    APISaveReportEntryResponse,
    APIDeletedReportEntryResponse,
    APIGetVRReportEntryResponse, APIGetReportEntryResponse, APIGetRejectReportEntryResponse
)
from v2.reporting.service import (
    delete_encounter_report_entry,
    save_encounter_patient_report_entry,
    save_encounter_report_icd_entry,
    get_vr_report_entry_by_encounter_id, create_encounter_patient_report_entry,
    create_encounter_report_icd_entry, get_output_report_by_batch_id, get_reject_report_by_batch_id,
)

reporting = Blueprint(REPORTING_V2, __name__)


@reporting.route("/batch/<batch_id>/output-report", methods=[const.GET])
@jwt_required
def get_output_report_by_batch_id_request(batch_id) -> Response:
    """
    Get Output Report for Batch id.
    ---
    get:
        tags:
            - Reporting -v2
        description: Get Output Report for Batch id.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Get Output Report for Batch id.
                content:
                    application/json:
                        schema: APIGetReportEntryResponse
        security:
            - bearerAuth: []
    """
    response_schema = APIGetReportEntryResponse()
    response_list = get_output_report_by_batch_id(batch_id)
    response_envelope = {REPORT: response_list}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@reporting.route("/batch/<batch_id>/reject-report", methods=[const.GET])
@jwt_required
def get_reject_report_by_batch_id_request(batch_id) -> Response:
    """
    Get Output Report for Batch id.
    ---
    get:
        tags:
            - Reporting -v2
        description: Get Output Report for Batch id.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Get Output Report for Batch id.
                content:
                    application/json:
                        schema: APIGetReportEntryResponse
        security:
            - bearerAuth: []
    """
    response_schema = APIGetRejectReportEntryResponse()
    response_list = get_reject_report_by_batch_id(batch_id)
    response_envelope = {REPORT: response_list}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@reporting.route("/encounter/<encounter_id>/patient", methods=[const.GET])
@jwt_required
def get_encounter_vr_report_entry_data_by_encounter_id_request(encounter_id) -> Response:
    """
    Get reporting patient entry data for Encounter.
    ---
    get:
        tags:
            - Reporting -v2
        description: Get reporting patient entry data for Encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: VR Report Entry
                content:
                    application/json:
                        schema: APIGetVRReportEntryResponse
        security:
            - bearerAuth: []
    """
    response_schema = APIGetVRReportEntryResponse()
    response_dict = get_vr_report_entry_by_encounter_id(
        encounter_id,
        return_raw=True
    )
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@reporting.route("/encounter/<encounter_id>/patient", methods=[const.POST])
@jwt_required
def create_encounter_patient_report_entry_request(encounter_id) -> Response:
    """
    Create reporting patient entry data for Encounter.
    ---
    put:
        tags:
            - Reporting -v2
        description: Create reporting patient entry data for Encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Entry Saved
                content:
                    application/json:
                        schema: APISaveReportEntryResponse
        security:
            - bearerAuth: []
    """
    response_schema = APISaveReportEntryResponse()
    response_dict = create_encounter_patient_report_entry(encounter_id)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@reporting.route("/encounter/<encounter_id>/patient", methods=[const.PUT])
@jwt_required
def save_encounter_patient_report_entry_request(encounter_id) -> Response:
    """
    Save reporting patient entry data for Encounter.
    ---
    put:
        tags:
            - Reporting -v2
        description: Save reporting patient entry data for Encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APISaveReportEntryRequest
        responses:
            "200":
                description: Entry Saved
                content:
                    application/json:
                        schema: APISaveReportEntryResponse
        security:
            - bearerAuth: []
    """
    request_schema = APISaveReportEntryRequest()
    response_schema = APISaveReportEntryResponse()
    request_data = {
        "encounterId": encounter_id,
        **request.json
    }
    validated_request = request_schema.load(request_data)
    response_dict = save_encounter_patient_report_entry(
        **validated_request
    )
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@reporting.route("/encounter/<encounter_id>/icd-code", methods=[const.POST])
@jwt_required
def create_encounter_report_icd_entry_request(encounter_id) -> Response:
    """
    create icd reporting entry data for Encounter icd codes.
    ---
    put:
        tags:
            - Reporting -v2
        description: create icd reporting entry data for Encounter icd codes.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Entry Saved
                content:
                    application/json:
                        schema: APISaveReportEntryResponse
        security:
            - bearerAuth: []
    """
    response_schema = APISaveReportEntryResponse()
    response_dict = create_encounter_report_icd_entry(
        encounter_id
    )
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@reporting.route("/encounter/<encounter_id>/icd-code", methods=[const.PUT])
@jwt_required
def save_encounter_report_icd_entry_request(encounter_id) -> Response:
    """
    Save reporting entry data for Encounter icd.
    ---
    put:
        tags:
            - Reporting -v2
        description: Save reporting entry data for Encounter icd.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APISaveReportEntryRequest
        responses:
            "200":
                description: Entry Saved
                content:
                    application/json:
                        schema: APISaveReportEntryResponse
        security:
            - bearerAuth: []
    """
    request_schema = APISaveReportEntryRequest()
    response_schema = APISaveReportEntryResponse()
    request_data = {
        "encounterId": encounter_id,
        **request.json
    }
    validated_request = request_schema.load(request_data)
    response_dict = save_encounter_report_icd_entry(
        **validated_request
    )
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@reporting.route("/encounter/<encounter_id>", methods=[const.DELETE])
@jwt_required
def delete_encounter_report_entry_request(encounter_id) -> Response:
    """
    Delete reporting entry data for Encounter.
    ---
    put:
        tags:
            - Reporting -v2
        description: Delete reporting entry data for Encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Entry Deleted
                content:
                    application/json:
                        schema: APIDeletedReportEntryResponse
        security:
            - bearerAuth: []
    """
    response_schema = APIDeletedReportEntryResponse()
    response_dict = delete_encounter_report_entry(encounter_id)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)
