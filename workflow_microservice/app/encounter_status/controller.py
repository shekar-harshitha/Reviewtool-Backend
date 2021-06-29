# -*- coding: utf-8 -*-
"""app.encounter_status.controller.py

This module handles the api layer for all encounter status CRUD methods.
"""
from flask import request, Blueprint, Response, make_response
from flask_jwt_extended import jwt_required
from logger import BaseLogger
import constants as const
from app.controller import controller_wrapper
from app.encounter_status.schema import (
    APIUpdateEncounterStatusRequestSchema,
    APIUpdateEncounterStatusResponseSchema,
    APIGetEncounterStatusResponseSchema,
)
from app.encounter_status.service import (
    add_or_update_encounter_status, get_encounter_status_by_encounter_id
)
from app.encounter_status.constants import ENCOUNTER_STATUS_V2, ENCOUNTER_STATUS

encounter_status = Blueprint(ENCOUNTER_STATUS_V2, __name__)

logger = BaseLogger('Encounter Status Controller')


@encounter_status.route("/", methods=[const.PUT])
@jwt_required
@controller_wrapper(logger=logger, msg='Update Encounter Status', details=['workflow_id', 'entity_id', 'service'])
def update_encounter_status_request() -> Response:
    """
    Create or Update Encounter Status for an Encounter
    ---
    put:
        tags:
            - Encounter-status
        description: Update Status for an Encounter.
        requestBody:
            content:
                application/json:
                    schema: APIUpdateMedicalRecordStatusRequestSchema
        responses:
            "200":
                description: attestation id
                content:
                    application/json:
                        schema: APIUpdateMedicalRecordStatusResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIUpdateEncounterStatusRequestSchema()
    response_schema = APIUpdateEncounterStatusResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = add_or_update_encounter_status(
        **validated_request
    )
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@encounter_status.route("/encounter/<encounter_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Encounter Status', details=['encounter_id'])
def get_encounter_status_request(encounter_id) -> Response:
    """
    Get EncounterStatus objet by Encounter id
    ---
    get:
        tags:
            - Encounter status
        description: Get EncounterStatus objet by Encounter id
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Encounter Status Object
                content:
                    application/json:
                        schema: APIGetEncounterStatusResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APIGetEncounterStatusResponseSchema()
    response_dict = get_encounter_status_by_encounter_id(
        encounter_id,
        return_raw=True
    )
    envelope = {ENCOUNTER_STATUS: response_dict}
    validated_response = response_schema.dump(envelope)
    return make_response(validated_response, 200)
