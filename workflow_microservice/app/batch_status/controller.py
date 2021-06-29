# -*- coding: utf-8 -*-
"""app.batch_status.controller.py

This module handles the api layer for all batch status CRUD methods.
"""
from flask import request, Blueprint, Response, make_response
from flask_jwt_extended import jwt_required

from app.controller import controller_wrapper
from logger import BaseLogger
import constants as const
from app.batch_status.schema import (
    APIUpdateBatchStatusRequestSchema,
    APIUpdateBatchStatusResponseSchema,
    APIGetBatchStatusResponseSchema,
)
from app.batch_status.service import (
    add_or_update_batch_status, get_batch_status_by_batch_id
)
from app.batch_status.constants import BATCH_STATUS_V2, BATCH_STATUS

batch_status = Blueprint(BATCH_STATUS_V2, __name__)

logger = BaseLogger('Batch Status Controller')


@batch_status.route("/", methods=[const.PUT])
@jwt_required
@controller_wrapper(logger=logger, msg='Update Batch Status', details=['workflow_id', 'entity_id'])
def update_batch_status_request() -> Response:
    """
    Create or Update Batch Status for an Batch
    ---
    put:
        tags:
            - Batch-status
        description: Update Status for an Batch.
        requestBody:
            content:
                application/json:
                    schema: APIUpdateBatchStatusRequestSchema
        responses:
            "200":
                description: attestation id
                content:
                    application/json:
                        schema: APIUpdateBatchStatusResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIUpdateBatchStatusRequestSchema()
    response_schema = APIUpdateBatchStatusResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = add_or_update_batch_status(
        **validated_request
    )
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@batch_status.route("/batch/<batch_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Batch Status', details=['batch_id'])
def get_batch_status_request(batch_id) -> Response:
    """
    Get BatchStatus objet by Batch id
    ---
    get:
        tags:
            - Batch status
        description: Get BatchStatus objet by Batch id
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Batch Status Object
                content:
                    application/json:
                        schema: APIGetBatchStatusResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APIGetBatchStatusResponseSchema()
    response_dict = get_batch_status_by_batch_id(
        batch_id,
        return_raw=True
    )
    envelope = {BATCH_STATUS: response_dict}
    validated_response = response_schema.dump(envelope)
    return make_response(validated_response, 200)
