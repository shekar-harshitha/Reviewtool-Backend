# -*- coding: utf-8 -*-
"""v2.attestation.controller.py

This module handles the api layer for all attestation CRUD methods.
"""
from flask import Blueprint, Response, make_response, request
from flask_jwt_extended import jwt_required

import constants as const
from v2.attestation.constants import ATTESTATION_V2
from v2.attestation.schema import APICreateAttestationRequest, APIListOfAttestationResponse
from v2.attestation.service import create_attestation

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
                description: created encounter data
                content:
                    application/json:
                        schema: APIListOfAttestationResponse
        security:
            - bearerAuth: []
    """
    request_schema = APICreateAttestationRequest()
    response_schema = APIListOfAttestationResponse()
    validated_request = request_schema.load(request.json)
    response_dict = create_attestation(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)
