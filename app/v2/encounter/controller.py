# -*- coding: utf-8 -*-
"""v2.encounter.controller.py

This module handles the api layer for all encounter CRUD methods.
"""
from flask import Blueprint, Response, request, make_response
from flask_jwt_extended import jwt_required

import constants as const
from v2.encounter.schema import APIAddEncounterRequestSchema
from v2.encounter.service import create_encounter


encounter = Blueprint('encounter_v2', __name__)


@encounter.route("/", methods=[const.POST])
@jwt_required
def add_encounter() -> Response:
    """
    Create an encounter. Requires the MedicalRecord id and Encounter start/end page ids.
    You have an option of providing a list of Labels for visit recognition.
    ---
    post:
        tags:
            - Encounter-v2
        description: Create an encounter. Requires the MedicalRecord id and Encounter start/end page
            ids.
            You have an option of providing a list of Labels for visit recognition.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APIAddEncounterRequestSchema
        responses:
            "200":
                description: 200 get largest DOS id used was successful
                content:
                    application/json:
                        schema: Encounter
        security:
            - bearerAuth: []
    """

    schema = APIAddEncounterRequestSchema()
    validated_request = schema.load(request.json)
    encounter_dict = create_encounter(**validated_request)
    return make_response(encounter_dict, 200)
