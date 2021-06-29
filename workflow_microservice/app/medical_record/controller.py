# -*- coding: utf-8 -*-
"""app.medical_record.controller.py

This module handles the api layer for all MedicalRecord CRUD methods.
"""
from flask import request, Blueprint, Response, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.controller import controller_wrapper
from logger import BaseLogger
import constants as const
from manage import admin_required
from app.medical_record.schema import (
    APIAddMedicalRecordRequestSchema,
    APIUpdateMedicalRecordRequestSchema,
    APIAddMedicalRecordResponseSchema,
    APIListOfMedicalRecordResponseSchema,
    APIUpdateMedicalRecordResponseSchema,
    APISignedURLResponseSchema,
    APIGetWorkflowMedicalRecordQuery,
    APIListOfMedicalRecordResponseSchema,
    APIMedicalRecordResponseSchema, APIReinstateMedicalRecordRequestSchema,
)
from app.medical_record.constants import (
    MEDICAL_RECORD_V2,
    MEDICAL_RECORDS,
)
from app.medical_record.service import (
    create_medical_record,
    get_medical_record_by_id,
    update_medical_record_by_id,
    get_medical_record_pdf,
    get_medical_records_for_workflow, reinstate_medical_record, reprocess_medical_record,
)

logger = BaseLogger('Medical Record Controller')

medical_record = Blueprint(MEDICAL_RECORD_V2, __name__)


@medical_record.route("/", methods=[const.POST])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Adding Medical Record', details=['batch_id', 'file_name'])
def add_medical_record() -> Response:
    """
    Add a MedicalRecord object to the database and link to Batch.
    ---
    post:
        tags:
            - Medical Records
        description: Add a MedicalRecord object to the database and link to Batch.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APIAddMedicalRecordRequestSchema
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIAddMedicalRecordResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIAddMedicalRecordRequestSchema()
    response_schema = APIAddMedicalRecordResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = create_medical_record(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@medical_record.route("/", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Medical Records Assigned to User', details=['status'])
def get_medical_records_for_workflow_request() -> Response:
    """
    Get all MedicalRecords assigned for a user.
    ---
    get:
        tags:
            - Medical Records
        description: Get all MedicalRecords assigned to a user.
        parameters:
            - in: header
              schema: JWTAuthorizationSchema
            - in: query
              schema: APIGetWorkflowMedicalRecordQuery
        responses:
            "200":
                description: All MedicalRecords assigned to a user.
                content:
                    application/json:
                        schema: APIListOfMedicalRecordResponseSchema
        security:
            - bearerAuth: []
    """
    query_param_schema = APIGetWorkflowMedicalRecordQuery()
    response_schema = APIListOfMedicalRecordResponseSchema()

    # get user id from JWT
    user_id = get_jwt_identity()

    # get query params
    validated_query_params = query_param_schema.load(request.values)
    status = validated_query_params.get('status')
    pagination = query_param_schema.get_pagination_values(request.values)
    query = query_param_schema.get_search_values(request.values)
    response_list, pagination = get_medical_records_for_workflow(
        user_id,
        status=status,
        pagination=pagination,
        query=query,
    )
    response_envelope = {MEDICAL_RECORDS: response_list, **pagination,}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@medical_record.route("/<medical_record_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Medical Record by Id', details=['medical_record_id'])
def get_medical_record_by_id_request(medical_record_id: str) -> Response:
    """
    Get a MedicalRecord by MedicalRecord Id as a list of batches.
    ---
    get:
        tags:
            - Medical Records
        description: Get MedicalRecord by MedicalRecord ID.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: retrieved Medical Record
                content:
                    application/json:
                        schema: APIListOfMedicalRecordResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APIListOfMedicalRecordResponseSchema()
    response_list = get_medical_record_by_id(
        medical_record_id,
        return_raw=True,
        get_status=True,
        get_batch_meta=True,
    )
    response_envelope = {MEDICAL_RECORDS: [response_list]}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@medical_record.route("/<medical_record_id>", methods=[const.PUT])
@jwt_required
@controller_wrapper(logger=logger, msg='Update Medical Record by Id', details=['medical_record_id'])
def update_medical_record(medical_record_id: str) -> Response:
    """
    Update MedicalRecord by MedicalRecord id.
    ---
    put:
        tags:
            - Medical Records
        description: Update MedicalRecord by Id.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateMedicalRecordRequestSchema
        responses:
            "200":
                description: updated MedicalRecord
                content:
                    application/json:
                        schema: APIUpdateMedicalRecordResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIUpdateMedicalRecordRequestSchema()
    response_schema = APIUpdateMedicalRecordResponseSchema()
    # made a breaking change on the Medical Record Collection
    request_raw = {
        **request.json,
        "comment": None,
    }
    validated_request = request_schema.load(request_raw)
    response_dict = update_medical_record_by_id(medical_record_id, **validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@medical_record.route("/get-pdf/<medical_record_id>")
@jwt_required
@controller_wrapper(logger=logger, msg='Get Medical Record PDF', details=['medical_record_id'])
def get_medical_record_pdf_request(medical_record_id: str) -> Response:
    """
    Get PDF for a MedicalRecord.
    ---
    get:
        tags:
            - Medical Records
        description: Get PDF for a MedicalRecord.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: retrieved Medical Records signed url
                content:
                    application/json:
                        schema: APISignedURLResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APISignedURLResponseSchema()
    response = get_medical_record_pdf(medical_record_id)
    response_envelope = {"url": response}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@medical_record.route("/reinstate/<medical_record_id>", methods=[const.PUT])
@jwt_required
@controller_wrapper(logger=logger, msg='Reinstate Medical Record', details=['medical_record_id'])
def reinstate_medical_record_request(medical_record_id: str) -> Response:
    """
    Reinstate Medical record to previous state.
    ---
    put:
        tags:
            - Medical Records
        description: Reinstate Medical record to previous state.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIReinstateMedicalRecordRequestSchema
        responses:
            "200":
                description: Success
                content:
                    application/json:
                        schema: APIMedicalRecordResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIReinstateMedicalRecordRequestSchema()
    response_schema = APIMedicalRecordResponseSchema()
    user_id = get_jwt_identity()
    request_to_validate = {
        **request.json,
        'userId': user_id
    }
    validated_request = request_schema.load(request_to_validate)
    response = reinstate_medical_record(medical_record_id, **validated_request)
    response_envelope = {"medical_record": response}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@medical_record.route("/reprocess/<medical_record_id>", methods=[const.POST])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Reprocess Medical Record', details=['medical_record_id'])
def reprocess_medical_record_request(medical_record_id: str) -> Response:
    """
    Reprocess Medical record by ML service.
    ---
    post:
        tags:
            - Medical Records
        description: Reprocess Medical record by ML service.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIReprocessMedicalRecordRequestSchema
        responses:
            "200":
                description: Success
                content:
                    application/json:
                        schema: APIMedicalRecordResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APIMedicalRecordResponseSchema()
    user_id = get_jwt_identity()
    response = reprocess_medical_record(medical_record_id, user_id)
    response_envelope = {"medical_record": response}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)
