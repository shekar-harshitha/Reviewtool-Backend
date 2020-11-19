# -*- coding: utf-8 -*-
"""v2.batch.controller.py

This module handles the api layer for all batch CRUD methods.
"""
from flask import request, Blueprint, Response, make_response
from flask_jwt_extended import jwt_required

import constants as const
from manage import admin_required
from v2.batch.constants import BATCHES_V2, BATCHES
from v2.batch.schema import (
    APIAddBatchRequestSchema,
    APIUpdateBatchRequestSchema,
    APIAddBatchResponseSchema,
    APIGetBatchesResponseSchema,
    APIUpdateBatchResponseSchema,
)
from v2.batch.service import (
    create_batch,
    get_all_batches,
    get_batch_by_id,
    update_batch_by_batch_id,
    get_medical_records
)
from v2.medical_record.constants import MEDICAL_RECORDS
from v2.medical_record.schema import APIListOfMedicalRecordResponseSchema

batches = Blueprint(BATCHES_V2, __name__)


@batches.route("/", methods=[const.POST])
@jwt_required
@admin_required
def add_batch() -> Response:
    """
    add a Batch object to the database.
    ---
    post:
        tags:
            - Batch-v2
        description: Create a Batch. optionally provide a list of Medical Record id to link.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APIAddBatchRequestSchema
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIAddBatchResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIAddBatchRequestSchema()
    response_schema = APIAddBatchResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = create_batch(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@batches.route("/", methods=[const.GET])
@jwt_required
@admin_required
def get_batches() -> Response:
    """
    Get all the batches as a list of batches.
    Only Accessible from Admin type user.
    ---
    get:
        tags:
            - Batch-v2
        description: Get all Batches.
        parameters: []
        requestBody: {}
        responses:
            "200":
                description: retrieved all batches.
                content:
                    application/json:
                        schema: APIGetBatchesResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APIGetBatchesResponseSchema()
    response_list = get_all_batches()
    response_envelope = {BATCHES: response_list}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@batches.route("/<batch_id>", methods=[const.GET])
@jwt_required
@admin_required
def get_batch(batch_id: str) -> Response:
    """
    Get a batch by Batch id as a list of batches.
    Only Accessible from Admin type user.
    ---
    get:
        tags:
            - Batch-v2
        description: Get Batch by Batch ID.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: retrieved batch
                content:
                    application/json:
                        schema: APIGetBatchesResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APIGetBatchesResponseSchema()
    raw_batch = get_batch_by_id(batch_id, True)
    response_envelope = {BATCHES: [raw_batch]}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@batches.route("/<batch_id>", methods=[const.PUT])
@jwt_required
@admin_required
def update_batch(batch_id: str) -> Response:
    """
    Update batch by batch id.
    Accepts a list of Objects to update identified by batch_id.
    editable fields ['priority', 'medical_records']
    Only Accessible from Admin type user.
    ---
    put:
        tags:
            - Batch-v2
        description: Get Batch by Batch ID.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateBatchRequestSchema
        responses:
            "200":
                description: retrieved batch
                content:
                    application/json:
                        schema: APIUpdateBatchResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIUpdateBatchRequestSchema()
    response_schema = APIUpdateBatchResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = update_batch_by_batch_id(batch_id=batch_id, **validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@batches.route("/<batch_id>/medical-records")
@jwt_required
@admin_required
def get_batches_medical_records(batch_id: str) -> Response:
    """
    Get a MedicalRecord by MedicalRecord Id as a list of batches.
    ---
    get:
        tags:
            - Batch-v2
        description: Get MedicalRecord by MedicalRecord ID.
        parameters:
            - name: batch_id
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
    medical_records = get_medical_records(batch_id)
    response_envelope = {MEDICAL_RECORDS: medical_records}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)
