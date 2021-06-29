# -*- coding: utf-8 -*-
"""app.encounter.controller.py

This module handles the api layer for all encounter CRUD methods.
"""
from flask import Blueprint, Response, request, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.controller import controller_wrapper
from logger import BaseLogger
import constants as const
from app.encounter.constants import ENCOUNTERS, ENCOUNTER_V2, LABEL
from app.encounter.schema import (
    APIAddEncounterRequestSchema, APIIsEncounterLabelValidRequestSchema,
    ListOfEncounters, Encounter,
    APIUpdateEncounterResponseSchema, APIUpdateEncounterLabelRequestSchema,
    APIUpdateEncounterLabelResponseSchema, EncounterLocationResponse,
    APIDeleteICDLabelRequestSchema, APIPutICDLabelRequestSchema,
    APIDeleteICDLabelLocationRequestSchema, APIGetEncounterResponseSchema
)
from app.encounter.service import (
    create_encounter, get_encounters_by_medical_record_id, update_encounter_validation,
    get_encounter_by_id, update_encounter_labels, get_label_data_by_encounter_id,
    delete_icd_label_on_encounter, update_icd_label_on_encounter, add_icd_label_on_encounter,
    delete_icd_label_location_on_encounter
)
from app.ocr.constants import PAGES
from app.ocr.schema import ListOfOCRPageSchema

encounter = Blueprint(ENCOUNTER_V2, __name__)

logger = BaseLogger('Encounter Controller')


@encounter.route("/", methods=[const.POST])
@jwt_required
@controller_wrapper(logger=logger, msg='Add Encounter', details=['medical_record_id', 'confidence_score'])
def add_encounter() -> Response:
    """
    Create an encounter. Requires the MedicalRecord id and Encounter start/end page ids.
    You have an option of providing a list of Labels for visit recognition.
    ---
    post:
        tags:
            - Encounter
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
    medical_record_id = validated_request.get("medical_record_id")
    confidence_score = validated_request.get("confidence_score")
    label_positions = validated_request.get("vr_recognition_labels")
    user_id = get_jwt_identity()
    response_dict = create_encounter(
        medical_record_id=medical_record_id,
        confidence_score=confidence_score,
        label_positions=label_positions,
        user_id=user_id
    )
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@encounter.route("/get-encounter/<encounter_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Encounter By Id', details=['encounter_id'])
def get_encounter_by_id_request(encounter_id: str) -> Response:
    """
    Get encounter by encounter_id
    ---
    get:
        tags:
            - Encounter
        description: Get encounter by encounter_id
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: Encounter was found.
                content:
                    application/json:
                        schema: Encounter
        security:
            - bearerAuth: []
    """
    response_schema = Encounter()
    encounters = get_encounter_by_id(
        encounter_id, get_status=True, get_vr_details=True, return_raw=True)
    validated_request = response_schema.dump(encounters)
    return make_response(validated_request, 200)


@encounter.route("/<medical_record_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Encounter By Medical Record Id', details=['medical_record_id'])
def get_encounters_by_medical_record(medical_record_id: str) -> Response:
    """
    Get Encounters for a given MedicalRecord id
    ---
    get:
        tags:
            - Encounter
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
    request_schema = APIGetEncounterResponseSchema()
    response_schema = ListOfEncounters()
    validated_request = request_schema.load(request.values)
    encounters = get_encounters_by_medical_record_id(
        medical_record_id,
        return_raw=True,
        ** validated_request
    )
    response_envelope = {ENCOUNTERS: encounters}
    validated_request = response_schema.dump(response_envelope)
    return make_response(validated_request, 200)


@encounter.route("/ocr/<medical_record_id>/<encounter_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get OCR Pages By Encounter Id', details=['medical_record_id', 'encounter_id'])
def get_ocr_pages_by_encounter(medical_record_id: str, encounter_id: str) -> Response:
    """
    DEPRECATED PLEASE SEE UNDER `OCR Pages` GET /v2/ocr/encounter/<encounter_id>

    Get OCR pages for a given Encounter.
    ---
    get:
        deprecated: true
        tags:
            - Encounter
        description: DEPRECATED PLEASE SEE UNDER `OCR Pages` GET /v2/ocr/encounter/<encounter_id>
            Get OCR pages for a given Encounter.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: OCR pages found.
                content:
                    application/json:
                        schema: ListOfOCRPageSchema
        security:
            - bearerAuth: []
    """
    from app.ocr.service import get_ocr_pages_for_encounter_id
    ocr_text = get_ocr_pages_for_encounter_id(encounter_id)
    response_schema = ListOfOCRPageSchema()
    response_envelope = {PAGES: ocr_text}
    validated_request = response_schema.dump(response_envelope)
    return make_response(validated_request, 200)


@encounter.route("/is-valid/<encounter_id>", methods=[const.PUT])
@jwt_required
@controller_wrapper(logger=logger, msg='Is Encounter Valid', details=['encounter_id'])
def is_encounter_valid(encounter_id: str) -> Response:
    """
    Update is_valid field on an encounter.
    ---
    put:
        tags:
            - Encounter
        description: Update is_valid field on an encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIIsEncounterValidRequestSchema
        responses:
            "200":
                description: Encounter was updated.
                content:
                    application/json:
                        schema: APIUpdateEncounterResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIIsEncounterLabelValidRequestSchema()
    response_schema = APIUpdateEncounterResponseSchema()
    validated_request = request_schema.load(request.json)
    updated_encounter_id = update_encounter_validation(
        encounter_id,
        **validated_request
    )
    validated_response = response_schema.dump(updated_encounter_id)
    return make_response(validated_response, 200)


@encounter.route("/update_label/<encounter_id>", methods=[const.PUT])
@jwt_required
@controller_wrapper(logger=logger, msg='Add Labels to Encounter', details=['encounter_id'])
def add_labels_to_encounter(encounter_id) -> Response:
    """
    Update Labels to Encounter.
    ---
    put:
        tags:
            - Encounter
        description: Update Label field on an encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateEncounterLabelRequestSchema
        responses:
            "200":
                description: Encounter was updated.
                content:
                    application/json:
                        schema: APIUpdateEncounterLabelResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIUpdateEncounterLabelRequestSchema()
    response_schema = APIUpdateEncounterLabelResponseSchema()
    validated_request = request_schema.load(request.json)
    validated_request['user_id'] = get_jwt_identity()
    updated_encounter_id = update_encounter_labels(
        encounter_id=encounter_id,
        prevent_duplicates=True,
        **validated_request
    )
    validated_response = response_schema.dump(updated_encounter_id)
    return make_response(validated_response, 200)


@encounter.route("/update-icd-label/<encounter_id>/<label_id>", methods=[const.DELETE])
@jwt_required
@controller_wrapper(
    logger=logger,
    msg='Delete ICD Label On Encounter',
    details=['encounter_id', 'label_id', 'user_Id', 'reason', 'comment']
)
def delete_icd_label_on_encounter_request(encounter_id, label_id) -> Response:
    """
    Delete icd label on Encounter.
    ---
    delete:
        tags:
            - Encounter-icd
        deprecated: true
        description: Delete icd label on Encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
            - name: label_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateEncounterLabelRequestSchema
        responses:
            "200":
                description: Encounter icd code was Deleted.
                content:
                    application/json:
                        schema: APIDeleteICDLabelResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIDeleteICDLabelRequestSchema()
    response_schema = Encounter()
    # if request has location values are present delete location
    if 'location' in request.json:
        request_schema = APIDeleteICDLabelLocationRequestSchema()
        validated_request = request_schema.load(request.json)
        updated_encounter = delete_icd_label_location_on_encounter(
            encounter_id,
            label_id,
            **validated_request
        )
    else:
        request_schema = APIDeleteICDLabelRequestSchema()
        validated_request = request_schema.load(request.json)
        updated_encounter = delete_icd_label_on_encounter(
            encounter_id,
            label_id,
            **validated_request
        )
    return make_response(response_schema.dump(updated_encounter), 200)


@encounter.route("/update-icd-label/<encounter_id>/<label_id>", methods=[const.PUT])
@jwt_required
@controller_wrapper(logger=logger, msg='Put ICD Label on Encounter', details=['encounter_id', 'label_id', 'user_Id'])
def put_icd_label_on_encounter_request(encounter_id, label_id) -> Response:
    """
    Update icd label on Encounter.
    ---
    put:
        tags:
            - Encounter-icd
        deprecated: true
        description: Update icd label on Encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateEncounterLabelRequestSchema
        responses:
            "200":
                description: Encounter icd code was Updated.
                content:
                    application/json:
                        schema: APIDeleteICDLabelResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIPutICDLabelRequestSchema()
    response_schema = Encounter()
    validated_request = request_schema.load(request.json)
    updated_encounter = update_icd_label_on_encounter(
        encounter_id,
        label_id,
        **validated_request
    )
    return make_response(response_schema.dump(updated_encounter), 200)


@encounter.route("/update-icd-label/<encounter_id>/<label_id>", methods=[const.POST])
@jwt_required
@controller_wrapper(logger=logger, msg='Post ICD Label On Encounter', details=['encounter_id', 'user_Id'])
def post_icd_label_on_encounter_request(encounter_id, label_id) -> Response:
    """
    create icd label on Encounter.
    ---
    post:
        tags:
            - Encounter-icd
        deprecated: true
        description: create icd label on Encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateEncounterLabelRequestSchema
        responses:
            "200":
                description: Encounter icd code was Updated.
                content:
                    application/json:
                        schema: APIDeleteICDLabelResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIPutICDLabelRequestSchema()
    response_schema = Encounter()
    validated_request = request_schema.load(request.json)
    updated_encounter = add_icd_label_on_encounter(
        encounter_id,
        **validated_request
    )
    return make_response(response_schema.dump(updated_encounter), 200)


@encounter.route("/label-detail/<encounter_id>/<label_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Label Data by Encounter Id', details=['encounter_id', 'label_id'])
def get_label_data_by_encounter_id_request(encounter_id: str, label_id: str) -> Response:
    """
    Get label data for Encounter.
    ---
    get:
        tags:
            - Encounter
        description: Get label data for Encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
            - name: label_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Label data.
                content:
                    application/json:
                        schema: EncounterLocationResponse
        security:
            - bearerAuth: []
    """
    response_schema = EncounterLocationResponse()
    label_data = get_label_data_by_encounter_id(encounter_id, label_id)
    response_envelope = {LABEL: label_data}
    validated_request = response_schema.dump(response_envelope)
    return make_response(validated_request, 200)
