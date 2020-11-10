# -*- coding: utf-8 -*-
"""v2.attestation.controller.py

This module handles the api layer for all attestation CRUD methods.
"""
from flask import Blueprint, Response, make_response, request
from flask_jwt_extended import jwt_required

import constants as const
from v2.attestation.constants import ATTESTATION_V2, ATTESTATION
from v2.attestation.schema import APICreateAttestationRequest, APIListOfAttestationResponse, \
    APIListOfAttestationIDsResponse
from v2.attestation.service import create_attestation, get_attestation_by_id

attestation = Blueprint(ATTESTATION_V2, __name__)


@attestation.route("/", methods=[const.POST])
@jwt_required
def post_attestation() -> Response:
    """
    Create an attestation of given type
    ---
    post:
        tags:
            - Attestation-v2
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
    response_dict = create_attestation(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@attestation.route("/<attestation_id>", methods=[const.GET])
@jwt_required
def get_attestation_by_id_request(attestation_id) -> Response:
    """
    Get an Attestation by id.
    ---
    get:
        tags:
            - Attestation-v2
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
