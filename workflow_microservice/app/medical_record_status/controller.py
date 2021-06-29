# -*- coding: utf-8 -*-
"""app.medical_record_status.controller.py

This module handles the api layer for all batch CRUD methods.
"""
from flask import request, Blueprint, Response, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.controller import controller_wrapper
from logger import BaseLogger
import constants as const
from app.medical_record_status.schema import (
    APIUpdateMedicalRecordStatusRequestSchema,
    APIUpdateMedicalRecordStatusResponseSchema,
    StateHistoriesResponseSchema,
    WorkflowStatesSchema)
from app.medical_record_status.service import (
    update_medical_record_status_by_id,
    get_state_history_of_medical_record, get_workflow_status_of_records_assigned_to_user,
    get_workflow_status_of_records_in_a_batch
)
from app.medical_record_status.constants import MEDICAL_RECORD_STATUS_V2, STATE_HISTORY

logger = BaseLogger('Medical Record Status Controller')

medical_record_status = Blueprint(MEDICAL_RECORD_STATUS_V2, __name__)


@medical_record_status.route("/<workflow_status_id>", methods=[const.PUT])
@jwt_required
@controller_wrapper(
    logger=logger,
    msg='Update Medical Record Status',
    details=['workflow_status_id', 'entity_id', 'reason']
)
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


@medical_record_status.route("/get-history/<medical_record_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Medical Record State History', details=['medical_record_id'])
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


@medical_record_status.route("/get-status-assigned-to-user", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Workflow Status of Records Assigned to User')
def get_workflow_status_of_records_assigned_to_user_request() -> Response:
    """
    Get all workflow states currently assigned to a user.
    ---
    get:
        tags:
            - Medical Record Status
        description: Get all workflow states currently assigned to a user.
        responses:
            "200":
                description: list of workflow state histories currently assigned to a user.
                content:
                    application/json:
                        schema: WorkflowStatesSchema
        security:
            - bearerAuth: []
    """
    response_schema = WorkflowStatesSchema()

    # get user id from JWT
    user_id = get_jwt_identity()

    response_list = get_workflow_status_of_records_assigned_to_user(user_id=user_id)
    response_envelope = {"workflow_state": response_list}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@medical_record_status.route("/get-status-in-batch/<batch_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Workflow Status of Records for a Batch', details=['batch_id'])
def get_workflow_status_of_records_in_a_batch_request(batch_id) -> Response:
    """
    Get all workflow states currently in a batch.
    ---
    get:
        tags:
            - Medical Record Status
        description: Get all workflow states currently assigned to a user.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: list of workflow state histories currently assigned to a user.
                content:
                    application/json:
                        schema: WorkflowStatesSchema
        security:
            - bearerAuth: []
    """
    response_schema = WorkflowStatesSchema()

    response_list = get_workflow_status_of_records_in_a_batch(batch_id)
    response_envelope = {"workflow_state": response_list}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)
