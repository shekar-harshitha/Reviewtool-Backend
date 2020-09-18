# -*- coding: utf-8 -*-
"""encounter.controller.py

This module handles the api layer for all encounter CRUD methods.
"""
from flask import request, Blueprint, Response
from flask_jwt_extended import jwt_required

import constants as const
from encounter.views import (
    get_patient_encounters,
    initialize_encounter,
    initialize_encounter_finalreviewtool,
    edit_encounter_response,
    update_encounter_end_position,
    get_encounter_attestations,
    add_dos_encounters,
    attestation_verification_view,
    get_nlp_data,
    deletion_encounter,
    update_attestation_view,
    get_last_dos_boundary
)
import encounter.constants as app_constants


encounter = Blueprint(app_constants.BLUEPRINT_NAME, __name__)


@encounter.route("/final-review-tool/add/<medical_record_id>", methods=[const.PUT])
@jwt_required
def add_encounter(medical_record_id: str) -> Response:
    """
    This API will create an encounter for the given medical record ID with the given dos
    boundary id and startPageId
    ---
    put:
        deprecated: true
        tags:
            - Encounter
        description: put an encounter for a given medical record.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema:
                        title: put encounter request Object
                        type: object
                        properties:
                            dosBoundaryId:
                                type: integer
                                examples: 24
                                required: true
                            startPageId:
                                type: string
                                examples: 5f2d88e9dcaef228d1e97279
                                required: true
        responses:
            "200":
                description: 200 put of the encounter was successful
                content:
                    application/json:
                        schema:
                            title: Put encounter response Object
                            type: object
                            properties:
                                encounterId:
                                    type: string
                                    example: 5e29a26bda60a14493bc0e34
        security:
            - bearerAuth: []
    """
    return initialize_encounter(request, medical_record_id)


@encounter.route("/add/<medical_record_id>", methods=[const.PUT])
@jwt_required
def add_encounter_final_review_tool(medical_record_id: str) -> Response:
    """
    This API will add encounter in encounter collection with the given dos, dob,
    patient_name and provider.
    ---
    put:
        tags:
            - Encounter
        description: put an encounter for a given medical record.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema:
                        title: put encounter request Object
                        type: object
                        properties:
                            dos:
                                type: string
                                format: date
                                example: 10/31/2020
                                required: true
                            dosBoundaryId:
                                type: integer
                                examples: 24
                                required: true
                            dateOfBirth:
                                type: string
                                format: date
                                example: 12/27/1998
                                required: true
                            provider:
                                type: string
                                examples: Jane Doe MD
                                required: true
                            providerCred:
                                type: string
                                examples: Jane Doe MD
                                required: true
                            providerName:
                                type: string
                                examples: Jane Doe
                                required: true
                            patientName:
                                type: string
                                examples: John Doe
                                required: true
                            startPageId:
                                type: string
                                examples: 5f2d88e9dcaef228d1e97279
                                required: true
                            endPageId:
                                type: string
                                examples: 5f2d88e9dcaef228d1e97279
                                required: false
                                description: if not provided startPageId is used as endPageId
        responses:
            "200":
                description: 200 put of the encounter was successful
                content:
                    application/json:
                        schema:
                            title: Put encounter response Object
                            type: object
                            properties:
                                dos:
                                    type: string
                                    format: date
                                    example: 01/23/2019
                                dob:
                                    type: string
                                    format: date
                                    example: 12/27/1998
                                dosBoundaryId:
                                    type: integer
                                    example: 1337
                                provider:
                                    type: string
                                    example: Jane Doe
                                providerCred:
                                    type: string
                                    example: MD
                                providerName:
                                    type: string
                                    example: Jane Doe MD
                                patientName:
                                    type: string
                                    example: John Doe
                                patientMSID:
                                    type: string
                                    example: 5e188c27181f25122004aa32
                                positions:
                                    title: positions
                                    type: object
                                    properties:
                                        startPageId:
                                            type: string
                                            example: 5f2d88e9dcaef228d1e97279
                                        endPageId:
                                            type: string
                                            example: 5f2d88e9dcaef228d1e97279
        security:
            - bearerAuth: []
    """
    return initialize_encounter_finalreviewtool(request, medical_record_id)


@encounter.route("/edit/<encounter_id>", methods=[const.PUT])
@jwt_required
def edit_encounter(encounter_id: str) -> Response:
    """
    Update an encounter with the given dos, dob, patient_name and provider.
    ---
    put:
        tags:
            - Encounter
        description: put an encounter for a given medical record.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema:
                        title: put encounter request Object
                        type: object
                        properties:
                            dos:
                                type: string
                                format: date
                                example: 10/31/2020
                                required: true
                            dob:
                                type: string
                                format: date
                                example: 12/27/1998
                                required: true
                            provider:
                                type: string
                                examples: Jane Doe MD
                                required: true
                            patientName:
                                type: string
                                examples: John Doe
                                required: true
        responses:
            "200":
                description: 200 put of the encounter was successful
                content:
                    application/json:
                        schema:
                            title: Put encounter response Object
                            type: object
                            properties:
                                dos:
                                    type: string
                                    format: date
                                    example: 01/23/2019
                                dob:
                                    type: string
                                    format: date
                                    example: 12/27/1998
                                dosBoundaryId:
                                    type: integer
                                    example: 1337
                                provider:
                                    type: string
                                    example: Jane Doe
                                providerCred:
                                    type: string
                                    example: MD
                                providerName:
                                    type: string
                                    example: Jane Doe MD
                                patientName:
                                    type: string
                                    example: John Doe
                                patientMSID:
                                    type: string
                                    example: 5e188c27181f25122004aa32
                                positions:
                                    title: positions
                                    type: object
                                    properties:
                                        startPageId:
                                            type: string
                                            example: 5f2d88e9dcaef228d1e97279
                                        endPageId:
                                            type: string
                                            example: 5f2d88e9dcaef228d1e97279
        security:
            - bearerAuth: []
    """
    return edit_encounter_response(request, encounter_id)


@encounter.route("/last/<medical_record_id>", methods=[const.GET])
@jwt_required
def get_encounters_last_dos_boundary(medical_record_id: str) -> Response:
    """
    This will return the last DOS Boundary Number for a given Medical Record
    so the Review tool can set the next available boundary id.
    ---
    get:
        tags:
            - Encounter
        description: Get the last DOS Boundary Number for a given Medical Record so the Review tool
            can set the next available boundary id.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: 200 get largest DOS id used was successful
                content:
                    application/json:
                        schema:
                            title: last dos boundary for a given medical record response Object
                            type: object
                            properties:
                                boundaryNumber:
                                    type: integer
                                    example: 1337
                                message:
                                    type: string
                                    example: Last DOS boundary number returned successfully.
        security:
            - bearerAuth: []
    """
    return get_last_dos_boundary(medical_record_id)


@encounter.route("/attestations/<encounter_id>", methods=[const.GET])
@jwt_required
def get_attestations(encounter_id: str) -> Response:
    """
    Get an encounters attestations for the given encounter id.
    ---
    get:
        tags:
            - Encounter
        description: Get an encounters attestations for the given encounter id.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: 200 get largest DOS id used was successful
                content:
                    application/json:
                        schema:
                            title: last dos boundary for a given medical record response Object
                            type: object
                            properties:
                                attestation:
                                    title:
                                    type: object
                                    properties:
                                        clinicianSignature:
                                            type: string
                                            example: no
                                        credentials:
                                            type: string
                                            example: no
                                        patientDob:
                                            type: string
                                            example: yes
                                        patientName:
                                            type: string
                                            example: yes
                                        userId:
                                            type: string
                                            example: 5df239e3e99d47dacb4f6a15
                                        timestamp:
                                            type: string
                                            format: date
                                            example: "2020-01-01 15:28:42.283000"
                                attestationNo:
                                    title: user attestation of No
                                    type: array
                                    items:
                                        type: string,
                                        example: objectId to No Clinical Signature Present
        security:
            - bearerAuth: []
    """
    return get_encounter_attestations(encounter_id)


@encounter.route("/get/<medical_record_id>", methods=[const.GET])
def get_encounters(medical_record_id):
    """
    API Call to get encounters of a MedicalRecord.
    ---
    get:
        tags:
            - Encounter
        description: API Call to get encounters of a patient with attestation
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: 200 get encounters related to a Medical Record was successful
                content:
                    application/json:
                        schema:
                            title: List of Encounters
                            type: array
                            items:
                                title: List of Encounters
                                type: object
                                properties:
                                    encounterObjectId:
                                        type: string
                                        example: 5f51058aa62f8f0cfbdfe27b
                                    dateOfService:
                                        type: string
                                        format: date
                                        example: 10/02/2020
                                    patientName:
                                        type: string
                                        example: John Doe
                                    provider:
                                        type: string
                                        example: Jane Doe
                                    providerName:
                                        type: string
                                        example: Jane Doe
                                    providerCred:
                                        type: string
                                        example: Jane Doe MD
                                    dateOfBirth:
                                        type: string
                                        format: date
                                        example: 12/27/1988
                                    dosBoundaryId:
                                        type: integer
                                        example: 1
                                    attestation:
                                        type: object
                                        properties:
                                            clinicianSignature:
                                                type: string
                                                example: no
                                            credentials:
                                                type: string
                                                example: no
                                            patientDob:
                                                type: string
                                                example: yes
                                            patientName:
                                                type: string
                                                example: yes
                                            userId:
                                                type: string
                                                example: 5df239e3e99d47dacb4f6a15
                                            timestamp:
                                                type: string
                                                format: date
                                                example: "2020-01-01 15:28:42.283000"
                                    attestationNo:
                                        title: user attestation of No
                                        type: array
                                        items:
                                            type: string,
                                            example: objectId to attestation Signature Present
        security: {}
    """
    return get_patient_encounters(medical_record_id)


@encounter.route("/update/<encounter_id>", methods=[const.PUT])
def update_encounter_end_page(encounter_id):
    """
    Update an encounter's endPageId
    ---
    put:
        tags:
            - Encounter
        description: Update an encounter's endPageId
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            description: Update Encounter end position request
            content:
                application/json:
                    schema:
                        type: object
                        properties:
                            endPageId:
                                type: string
                                example: 5f2d88e9dcaef228d1e97279
        responses:
            "200":
                description: 200 put encounter's last_page_id was successful
                content:
                    application/json:
                        schema:
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: Encounter end page entry is updated
        security: {}
    """
    return update_encounter_end_position(request, encounter_id)


@encounter.route("/delete/<medical_record_id>/<dos_id>", methods=[const.PATCH])
@jwt_required
def delete_encounter(medical_record_id, dos_id):
    """
    Deletes an encounter
    ---
    patch:
        tags:
            - Encounter
        description: Delete an encounter
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
            - name: dos_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: 200 PATCH encounter was successful
                content:
                    application/json:
                        schema:
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: Encounter end page entry is updated
        security:
            - bearerAuth: []
    """
    return deletion_encounter(medical_record_id, dos_id)


@encounter.route("/update-attestation/<encounter_id>", methods=[const.PATCH])
@jwt_required
def update_attestation(encounter_id):
    """
    API Call to update attestation for specific encounterID
    ---
    patch:
        tags:
            - Encounter
        description: update attestation for a specific encounter
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            description: 200 PATCH encounter was successful
            content:
                application/json:
                    schema:
                        title:
                        type: object
                        properties:
                            attestation:
                                type: object
                                properties:
                                    clinicianSignature:
                                        type: string
                                        example: no
                                        enum:
                                            - yes
                                            - no
                                    credentials:
                                        type: string
                                        example: no
                                        enum:
                                            - yes
                                            - no
                                    patientDob:
                                        type: string
                                        example: no
                                        enum:
                                            - yes
                                            - no
                                    patientName:
                                        type: string
                                        example: no
                                        enum:
                                            - yes
                                            - no
                                    hccPresent:
                                        type: string
                                        example: no
                                        enum:
                                            - yes
                                            - no
                            userId:
                                type: string
                                example: 5e8a6de0db1031ac2e224e57
                            status:
                                type: string
                                example: 5e8a6ddedb1031ac2e224dee
        responses:
            "200":
                description: 200 PATCH encounter was successful
                content:
                    application/json:
                        schema:
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: attestation updated successfully
        security:
            - bearerAuth: []
    """
    return update_attestation_view(request, encounter_id)


@encounter.route("/dos/<encounter_id>", methods=[const.PUT])
def add_dos(encounter_id):
    """
    Add dos to an encounter
    ---
    put:
        tags:
            - Encounter
        description: Add dos id for a given encounter.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            description: 200 PUT encounter was successful
            content:
                application/json:
                    schema:
                        title:
                        type: object
                        properties:
                            dos:
                                type: integer
                                example: 1337
        responses:
            "200":
                description: 200 PUT encounter was successful
                content:
                    application/json:
                        schema:
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: Encounter dos entry is updated
        security: {}
    """
    return add_dos_encounters(request, encounter_id)


@encounter.route("/verify-attestations/<medical_record_id>", methods=[const.GET])
@jwt_required
def attestation_verification(medical_record_id: str) -> Response:
    """
    Verify attestation for a given medical record id.
    ---
    get:
        tags:
            - Encounter
        description: Validates that all given encounters for a given Medical record have an
            attestation attached
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: 200 GET encounter was successful
                content:
                    application/json:
                        schema:
                            type: object
                            properties:
                                isEncountersAttested:
                                    type: boolean
                                    example: true
        security:
            - bearerAuth: []
    """
    return attestation_verification_view(medical_record_id)


@encounter.route("/show-pages/<encounter_id>", methods=[const.GET])
@jwt_required
def nlp_data(encounter_id: str) -> Response:
    """
    This API will get the NLP data for the given encounter
    ---
    get:
        tags:
            - Encounter
        description: Validates that all given encounters for a given Medical record have an
            attestation attached
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: 200 GET encounter was successful
                content:
                    application/json:
                        schema:
                            type: object
                            properties:
                                pages:
                                    type: object
                                    properties:
                                        pageID:
                                            type: string
                                            example: 5e2ad7b0a01c8f669a8c306e
                                        page:
                                            type: integer
                                            example: 1
                                        pageText:
                                            type: boolean
                                            example: true
        security:
            - bearerAuth: []
    """
    return get_nlp_data(encounter_id)
