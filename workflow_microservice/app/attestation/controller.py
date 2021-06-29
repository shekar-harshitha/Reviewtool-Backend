# -*- coding: utf-8 -*-
"""app.attestation.controller.py

This module handles the api layer for all attestation CRUD methods.
"""
from flask import Blueprint, Response, make_response, request
from flask_jwt_extended import jwt_required

import constants as const
from app.attestation.constants import (
    ATTESTATION_V2,
    ATTESTATION
)
from app.attestation.schema import (
    APICreateAttestationRequest,
    APIListOfAttestationResponse,
    APIListOfAttestationIDsResponse,
    APICreateMissingEntityAttestationRequest,
    APIGetEscalationAttestationRequest
)
from app.attestation.service import (
    create_attestation,
    get_attestation_by_id,
    create_soft_reject_attestation,
    get_attestation_by_entity_id
)
from logger import BaseLogger
from app.controller import controller_wrapper

attestation = Blueprint(ATTESTATION_V2, __name__)
logger = BaseLogger('Attestation Controller')

@attestation.route("/", methods=[const.POST])
@jwt_required
@controller_wrapper(logger=logger, msg='Create Attestation', details=['user_id', 'entity_id', 'attestation_type', 'phase'])
def post_attestation() -> Response:
    """
    Create an attestation of given type
    ---
    post:
        tags:
            - Attestation
        description: Create an Attestation for given type and step.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APICreateAttestationRequest
        responses:
            "200":
                description: created attestation id
                content:
                    application/json:
                        schema: APIListOfAttestationIDsResponse
        security:
            - bearerAuth: []
    """
    request_schema = APICreateAttestationRequest()
    response_schema = APIListOfAttestationIDsResponse()
    validated_request = request_schema.load(request.json)
    response = create_attestation(**validated_request)
    attestation_envelope = {ATTESTATION: [response]}
    validated_response = response_schema.dump(attestation_envelope)
    return make_response(validated_response, 200)


@attestation.route("/<attestation_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Attestation By Id', details=['attestation_id'])
def get_attestation_by_id_request(attestation_id) -> Response:
    """
    Get an Attestation by id.
    ---
    get:
        tags:
            - Attestation
        description: Get an Attestation by id.
        parameters:
            - name: attestation_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: Attestation id
                content:
                    application/json:
                        schema: APIListOfAttestationResponse
        security:
            - bearerAuth: []
    """
    response_schema = APIListOfAttestationResponse()
    response = get_attestation_by_id(attestation_id, return_raw=True)
    attestation_envelope = {ATTESTATION: [response]}
    validated_response = response_schema.dump(attestation_envelope)
    return make_response(validated_response, 200)


@attestation.route("/entity-id/<entity_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Attestation By Entity Id', details=['entity_id', 'attestation_type', 'phase'])
def get_attestation_by_entity_id_request(entity_id) -> Response:
    """
    Get an Attestation by its entity id.
    ---
    get:
        tags:
            - Attestation
        description: Get an Entity by id.
        parameters:
            - name: entity-id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIGetEscalationAttestationRequest
        responses:
            "200":
                description: Attestation id
                content:
                    application/json:
                        schema: APIListOfAttestationResponse
        security:
            - bearerAuth: []
    """
    request_schema = APIGetEscalationAttestationRequest()
    response_schema = APIListOfAttestationResponse()
    validated_request = request_schema.load(request.values)
    response = get_attestation_by_entity_id(
        entity_id=entity_id,
        return_raw=True,
        **validated_request,
    )
    attestation_envelope = {ATTESTATION: [response]}
    validated_response = response_schema.dump(attestation_envelope)
    return make_response(validated_response, 200)


@attestation.route("/missing-entity", methods=[const.POST])
@jwt_required
@controller_wrapper(
    logger=logger,
    msg='Create an Attestation for missing Encounter or Label',
    details=['user_id', 'entity_id', 'phase', 'comment', 'reason']
)
def post_escalation_attestation() -> Response:
    """
    Create an Attestation for missing Encounter or Label
    ---
    post:
        tags:
            - Attestation
        description: create an Attestation for missing Encounter or Label.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APICreateMissingEntityAttestationRequest
        responses:
            "200":
                description: Attestation id
                content:
                    application/json:
                        schema: APIListOfAttestationResponse
        security:
            - bearerAuth: []
    """
    request_schema = APICreateMissingEntityAttestationRequest()
    response_schema = APIListOfAttestationIDsResponse()
    validated_request = request_schema.load(request.json)
    response = create_soft_reject_attestation(**validated_request)
    attestation_envelope = {ATTESTATION: [response]}
    validated_response = response_schema.dump(attestation_envelope)
    return make_response(validated_response, 200)
