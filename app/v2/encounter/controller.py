# -*- coding: utf-8 -*-
"""v2.encounter.controller.py

This module handles the api layer for all encounter CRUD methods.
"""
from flask import Blueprint, Response, request, make_response
from flask_jwt_extended import jwt_required

import constants as const
from v2.encounter.constants import ENCOUNTERS, ENCOUNTERV2
from v2.encounter.schema import APIAddEncounterRequestSchema, ListOfEncounters, Encounter
from v2.encounter.service import create_encounter, get_encounters_by_medical_record_id


encounter = Blueprint(ENCOUNTERV2, __name__)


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
                description: created encounter data
                content:
                    application/json:
                        schema: Encounter
        security:
            - bearerAuth: []
    """
    request_schema = APIAddEncounterRequestSchema()
    response_schema = Encounter()
    validated_request = request_schema.load(request.json)
    response_dict = create_encounter(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@encounter.route("/<medical_record_id>", methods=[const.GET])
@jwt_required
def get_encounters_by_medical_record(medical_record_id: str) -> Response:
    """
    Get Encounters for a given MedicalRecord id
    ---
    get:
        tags:
            - Encounter-v2
        description: Get Encounters for a medical record.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: Encounters for given MedicalRecord id.
                content:
                    application/json:
                        schema: ListOfEncounters
        security:
            - bearerAuth: []
    """
    response_schema = ListOfEncounters()
    encounters = get_encounters_by_medical_record_id(medical_record_id)
    from pprint import pprint
    if encounters:
        pprint(encounters[0])
    request_envelope = {ENCOUNTERS: encounters}
    validated_request = response_schema.dump(request_envelope)
    return make_response(validated_request, 200)
