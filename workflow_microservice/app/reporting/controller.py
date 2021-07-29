# -*- coding: utf-8 -*-
"""app.reporting.controller.py

This module handles the api layer for all batch CRUD methods.
"""
from apscheduler.schedulers.background import BackgroundScheduler
from flask import Blueprint, Response, make_response, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.controller import controller_wrapper
from logger import BaseLogger
import constants as const
from manage import admin_required
from app.reporting.constants import REPORTING_V2, REPORT, IS_COMPLETE, REJECT_REPORT_SENT
from app.reporting.schema import (
    APISaveReportEntryRequest,
    APISaveReportEntryResponse,
    APIDeletedReportEntryResponse,
    APIGetVRReportEntryResponse, APIGetReportEntryResponse, APIGetRejectReportEntryResponse,
    APIGetBatchesForReportRequestSchema, APIPostReportForBatchRequestSchema,
    APIS3UploadSuccessResponseSchema, APISaveICDReportEntryRequest, APISaveICDReportEntryResponse,
    AttestationDataForValidateMRSchema
)
from app.reporting.service import (
    delete_encounter_report_entry,
    save_encounter_patient_report_entry,
    save_encounter_report_icd_entry,
    get_vr_report_entry_by_encounter_id, create_encounter_patient_report_entry,
    create_encounter_report_icd_entry, get_output_report_by_batch_id, get_reject_report_by_batch_id,
    upload_report_for_batch_id, validate_medical_record_report, create_batch_reports_if_not_present,
    can_submit_batch,
)

logger = BaseLogger('Reporting Controller')

reporting = Blueprint(REPORTING_V2, __name__)


@reporting.route("/batch/<batch_id>/output-report", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Output Report by Batch Id', details=['batch_id'])
def get_output_report_by_batch_id_request(batch_id) -> Response:
    """
    Get Output Report for Batch id.
    ---
    get:
        tags:
            - Reporting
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
    response_list, medical_record_count, plan = get_output_report_by_batch_id(batch_id)
    batch_is_complete, reject_report_is_sent = can_submit_batch(batch_id)
    response_envelope = {
        "medical_record_count": medical_record_count,
        REPORT: response_list,
        IS_COMPLETE: batch_is_complete,
        REJECT_REPORT_SENT: reject_report_is_sent,
        "plan": plan
    }
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@reporting.route("/batch/<batch_id>/reject-report", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Reject Report by Batch Id', details=['batch_id'])
def get_reject_report_by_batch_id_request(batch_id) -> Response:
    """
    Get Output Report for Batch id.
    ---
    get:
        tags:
            - Reporting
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
    response_envelope = {
        REPORT: response_list,
        "medical_record_count": len(response_list),
    }
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@reporting.route("/encounter/<encounter_id>/patient", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Encounter VR Report Entry Data by Encounter Id', details=['encounter_id'])
def get_encounter_vr_report_entry_data_by_encounter_id_request(encounter_id) -> Response:
    """
    Get reporting patient entry data for Encounter.
    ---
    get:
        tags:
            - Reporting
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
@controller_wrapper(logger=logger, msg='Get Encounter Patient Report Entry', details=['encounter_id'])
def create_encounter_patient_report_entry_request(encounter_id) -> Response:
    """
    Create reporting patient entry data for Encounter.
    ---
    put:
        tags:
            - Reporting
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
@controller_wrapper(logger=logger, msg='Save Encounter Patient Report Entry', details=['encounter_id'])
def save_encounter_patient_report_entry_request(encounter_id) -> Response:
    """
    Save reporting patient entry data for Encounter.
    ---
    put:
        tags:
            - Reporting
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
@controller_wrapper(logger=logger, msg='Create Encounter Report ICD Entry', details=['encounter_id'])
def create_encounter_report_icd_entry_request(encounter_id) -> Response:
    """
    create icd reporting entry data for Encounter icd codes.
    ---
    put:
        tags:
            - Reporting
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
@controller_wrapper(logger=logger, msg='Save Encounter Report ICD Entry', details=['encounter_id'])
def save_encounter_report_icd_entry_request(encounter_id) -> Response:
    """
    Save reporting entry data for Encounter icd.
    ---
    put:
        tags:
            - Reporting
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
                    schema: APISaveICDReportEntryRequest
        responses:
            "200":
                description: Entry Saved
                content:
                    application/json:
                        schema: APISaveICDReportEntryResponse
        security:
            - bearerAuth: []
    """
    request_schema = APISaveICDReportEntryRequest()
    response_schema = APISaveICDReportEntryResponse()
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
@controller_wrapper(logger=logger, msg='Delete Encounter Report Entry', details=['encounter_id'])
def delete_encounter_report_entry_request(encounter_id) -> Response:
    """
    Delete reporting entry data for Encounter.
    ---
    put:
        tags:
            - Reporting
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


@reporting.route("/batches", methods=[const.GET])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Get Batches for Report')
def get_batches_for_report_request() -> Response:
    """
    Get all batches by its current Batch Status Id.

    1) if report type is 'output'
        i) status must be present.
        ii) generate all batches with a status of the provided status field

    2) if report type is 'reject'
        generate all batches with a status of not in `New` or `Submitted`

    ---
    get:
        tags:
            - Reporting
        description: Get all batches by its current Batch Status Id.
            if report type is 'output'
                generate all batches with a status of `Complete`

            if report type is 'reject'
                generate all batches with a status of not in `New` or `Submitted`
        responses:
            "200":
                description: Batches by its current Batch Status Id.
                content:
                    application/json:
                        schema: APIGetBatchesResponseSchema
        security:
            - bearerAuth: []
    """
    from app.batch.schema import APIGetBatchesResponseSchema
    from app.batch.service import get_batches_for_report
    from app.batch.constants import BATCHES

    request_schema = APIGetBatchesForReportRequestSchema()
    response_schema = APIGetBatchesResponseSchema()
    validated_request = request_schema.load(request.values)

    if validated_request['report_type'] == 'output':
        if not validated_request['status']:
            raise ValidationError(f'status is required when generating an output report')

    response_list = get_batches_for_report(**validated_request)
    response_envelope = {BATCHES: response_list}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@reporting.route("/send-report/<batch_id>", methods=[const.POST])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Upload Report for Batch Id', details=['batch_id'])
def upload_report_for_batch_id_request(batch_id) -> Response:
    """
    Upload csv file to s3 bucket.

    if report type is 'output':
        Get output report for batch id
        Upload csv file to s3 bucket.
            file name should match {batch name}-output
        update batch status submitted.

    if report type is 'reject':
        Get Reject report for batch id
        Upload csv file to s3 bucket.
            file name should match {batch name}-reject

    ---
    get:
        tags:
            - Reporting
        description: Upload csv file to s3 bucket.
            if report type is 'output'
                Get output report for batch id
                Upload csv file to s3 bucket.
                    file name should match {batch name}-output
                update batch status submitted.

            if report type is 'reject'
                Get Reject report for batch id
                Upload csv file to s3 bucket.
                    file name should match {batch name}-reject
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Output report uploaded
                content:
                    application/json:
                        schema: csv
        security:
            - bearerAuth: []
    """
    request_schema = APIPostReportForBatchRequestSchema()
    response_schema = APIS3UploadSuccessResponseSchema()
    validated_request = request_schema.load(request.json)
    response_list = upload_report_for_batch_id(batch_id, **validated_request)
    validated_response = response_schema.dump(response_list)
    return make_response(validated_response, 200)


@reporting.route("/validate-report/<medical_record_id>", methods=[const.PUT])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Validate Medical Record for Report', details=['medical_record_id'])
def validate_medical_record_for_report(medical_record_id) -> Response:
    """
    Validate Medical Record as Rejected.

        upsert validated field to true

    ---
    put:
        tags:
            - Reporting
        description:         Validate Medical Record as Rejected.
            upsert validated field to true
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: AttestationDataForValidateMRSchema
            required: false
        responses:
            "200":
                description: Output report updated
                content:
                    application/json:
                        schema: APIGetRejectReportEntryResponse
        security:
            - bearerAuth: []
    """
    user_id = get_jwt_identity()
    attestation_data = None
    # can provide attestation data to create attestation here
    if request.json is not None:
        request_schema = AttestationDataForValidateMRSchema()
        attestation_data = request_schema.load(request.json)
    response_schema = APIGetRejectReportEntryResponse()
    response_list = validate_medical_record_report(medical_record_id, user_id, attestation_data)
    response_envelope = {REPORT: response_list}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@reporting.route("/create-report-entries/<batch_id>", methods=["POST"])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Create Report Entries', details=['batch_id'])
def create_report_entries(batch_id: str):
    """
    Create Batch Report Entries
    ---
    get:
        description: Create Batch Report Entries
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: Create Batch Report Entries.
                content:
                    application/json:
                        schema: dict
        security:
            - bearerAuth: []
    """
    sched = BackgroundScheduler()
    sched.add_job(create_batch_reports_if_not_present, 'date', kwargs={'batch_id': batch_id})
    sched.start()
    return make_response({'started': True}, 200)
