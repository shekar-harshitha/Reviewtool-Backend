# -*- coding: utf-8 -*-
"""workflow_management_view.controller.py

This module handles the api layer for all Medical Record and CRUD methods.
"""
from flask import request, Blueprint, Response
from flask_jwt_extended import jwt_required, get_jwt_claims, get_jwt_identity
from manage import admin_required
import constants as const
import authentication.constants as auth_const
from workflow_mangement_view.views import (
    update_assignee_view,
    update_state_view,
    update_comment_view,
    get_all_medical_charts,
    update_time_to_review_view,
    update_attestation_view,
    get_medical_charts_by_status,
    get_medical_charts_by_batch,
    get_medical_charts_by_chartid
)


update_workflow = Blueprint("view", __name__)


@update_workflow.route("/get-charts", methods=[const.GET])
@jwt_required
def medical_charts() -> (str, str):
    """
    Get all Medical Records.
    If user type is admin return all Medical_Records
    else return only Medical_Records assigned to the user.
    ---
    get:
        tags:
            - Medical Records
        description: Get all Medical Records.
            If user type is admin return all Medical_Records
            else return only Medical_Records assigned to the user.
        responses:
            "200":
                description: 200 get batches was successful
                content:
                    application/json:
                        schema:
                            title: List of Medical Record Object
                            type: array
                            items:
                                title: Medical Record Object
                                type: object
                                properties:
                                    _id:
                                        type: string
                                        example: 5e188c27181f25122004aa32
                                    patientId:
                                        type: string
                                        description: human readable id
                                        example: iQuarticDemo
                                    numberOfPages:
                                        type: integer
                                        description: number of pdf pages in the medical chart
                                        example: 6
                                    assigned_date:
                                        type: string
                                        format: date
                                        example: '2020-07-15'
                                    state:
                                        type: string
                                        description: id for state object
                                        example: 5e8a6ddedb1031ac2e224dee
                                    assigned:
                                        type: string
                                        description: id for user Medical Record is assigned to
                                        example: 5e8a6de0db1031ac2e224e57
                                    comment:
                                        type: string
                                        example: Test
                                    priority:
                                        type: string
                                        example: High
                                    type:
                                        type: string
                                        example: RxHCC
                                    batchName:
                                        type: string
                                        example: Cognisight_MA_2019_Summacare
        security:
            - bearerAuth: []
    """
    user_id = get_jwt_identity()
    user_type = get_jwt_claims().get(auth_const.USER_TYPE)
    return get_all_medical_charts(user_id, user_type)


@update_workflow.route("/get-chart/<medical_record_id>", methods=[const.GET])
@jwt_required
def medical_charts_chartid(medical_record_id: str) -> (str, str):
    """
    Get Medical Record by Medical Record id.
    ---
     get:
        tags:
            - Medical Records
        description: Get Medical Record by Medical Record id.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: 200 get batch by id was successful
                content:
                    application/json:
                        schema:
                            title: List of Medical Record Object
                            type: array
                            items:
                                title: Medical Record Object
                                type: object
                                properties:
                                    _id:
                                        type: string
                                        example: 5e188c27181f25122004aa32
                                    patientId:
                                        type: string
                                        description: human readable id
                                        example: iQuarticDemo
                                    numberOfPages:
                                        type: integer
                                        description: number of pdf pages in the medical chart
                                        example: 6
                                    assigned_date:
                                        type: string
                                        format: date
                                        example: '2020-07-15'
                                    state:
                                        type: string
                                        description: id for state object
                                        example: 5e8a6ddedb1031ac2e224dee
                                    assigned:
                                        type: string
                                        description: id for user Medical Record is assigned to
                                        example: 5e8a6de0db1031ac2e224e57
                                    comment:
                                        type: string
                                        example: Test
                                    priority:
                                        type: string
                                        example: High
                                    type:
                                        type: string
                                        example: RxHCC
                                    batchName:
                                        type: string
                                        example: Cognisight_MA_2019_Summacare
        security:
            - bearerAuth: []
    """
    return get_medical_charts_by_chartid(medical_record_id)


@update_workflow.route("/get-charts-status/<status_id>", methods=[const.GET])
@jwt_required
@admin_required
def medical_charts_status(status_id):
    """
    Get Medical Records by status_id.
    ---
    get:
        tags:
            - Medical Records
        description: Get Medical Records by status_id.
        parameters:
            - name: status_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: 200 get batch by status_id was successful
                content:
                    application/json:
                        schema:
                            title: List of Medical Record Object
                            type: array
                            items:
                                title: Medical Record Object
                                type: object
                                properties:
                                    _id:
                                        type: string
                                        example: 5e188c27181f25122004aa32
                                    patientId:
                                        type: string
                                        description: human readable id
                                        example: iQuarticDemo
                                    numberOfPages:
                                        type: integer
                                        description: number of pdf pages in the medical chart
                                        example: 6
                                    assigned_date:
                                        type: string
                                        format: date
                                        example: '2020-07-15'
                                    state:
                                        type: string
                                        description: id for state object
                                        example: 5e8a6ddedb1031ac2e224dee
                                    assigned:
                                        type: string
                                        description: id for user Medical Record is assigned to
                                        example: 5e8a6de0db1031ac2e224e57
                                    comment:
                                        type: string
                                        example: Test
                                    priority:
                                        type: string
                                        example: High
                                    type:
                                        type: string
                                        example: RxHCC
                                    batchName:
                                        type: string
                                        example: Cognisight_MA_2019_Summacare
        security:
            - bearerAuth: []
    """
    return get_medical_charts_by_status(status_id)


@update_workflow.route("/get-charts-batch/<batch_id>", methods=[const.GET])
@jwt_required
@admin_required
def medical_charts_batch(batch_id):
    """
    Get Medical Records by batch_id.
    ---
    get:
        tags:
            - Medical Records
        description: Get Medical Records by batch_id.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: 200 get batch by batch_id was successful
                content:
                    application/json:
                        schema:
                            title: List of Medical Record Object
                            type: array
                            items:
                                title: Medical Record Object
                                type: object
                                properties:
                                    _id:
                                        type: string
                                        example: 5e188c27181f25122004aa32
                                    patientId:
                                        type: string
                                        description: human readable id
                                        example: iQuarticDemo
                                    numberOfPages:
                                        type: integer
                                        description: number of pdf pages in the medical chart
                                        example: 6
                                    assigned_date:
                                        type: string
                                        format: date
                                        example: '2020-07-15'
                                    state:
                                        type: string
                                        description: id for state object
                                        example: 5e8a6ddedb1031ac2e224dee
                                    assigned:
                                        type: string
                                        description: id for user Medical Record is assigned to
                                        example: 5e8a6de0db1031ac2e224e57
                                    comment:
                                        type: string
                                        example: Test
                                    priority:
                                        type: string
                                        example: High
                                    type:
                                        type: string
                                        example: RxHCC
                                    batchName:
                                        type: string
                                        example: Cognisight_MA_2019_Summacare
        security:
            - bearerAuth: []
    """
    return get_medical_charts_by_batch(batch_id)


@update_workflow.route("/update-assignee/<medical_record_id>", methods=[const.PATCH])
@jwt_required
def update_assignee(medical_record_id: str):
    """
    Update assignee of Medical Record.
    ---
    patch:
        tags:
            - Medical Records
        description: Update assignee of Medical Record.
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
                        title: Update assignee Request Object
                        type: object
                        properties:
                            userId:
                                type: string
                                example: 5e188c27181f25122004aa32
                                description: Medical Record ID
                            state:
                                type: string
                                example: 5e8a6ddedb1031ac2e224dee
                                description: WorkFlow ID
        responses:
            "200":
                description: 200 update of Medical Records assignee was successful
                content:
                    application/json:
                        schema:
                            type: object
                            properties:
                                assignedDate:
                                    type: string
                                    format: date
                                    example: '2020-01-06'
        security:
            - bearerAuth: []
    """
    return update_assignee_view(request, medical_record_id)


@update_workflow.route("/update-attestation/<medical_record_id>", methods=[const.PUT])
@jwt_required
def update_attestation(medical_record_id):
    """
    Update the Medical Records attestation attribute in patientRecordStatus collection.
    ---
    put:
        tags:
            - Medical Records
        description: Update attestation of Medical Record.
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
                        title: Update attestation Request Object
                        type: object
                        properties:
                            attestor:
                                type: string
                                example: 5e188c27181f25122004aa32
                                description: Medical Record ID
                            attestationState:
                                type: string
                                example: 5e8a6ddedb1031ac2e224dee
                                description: WorkFlow ID
        responses:
            "200":
                description: 200 update of Medical Records attestation was successful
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
    return update_attestation_view(request, medical_record_id)


@update_workflow.route("/update-state/<medical_record_id>", methods=[const.PUT])
@jwt_required
def update_state(medical_record_id: str) -> Response:
    """
    Add state new state history object to a medical record.
    ---
    put:
        tags:
            - Medical Records
        description: Add state new state history object to a medical record.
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
                        title: Update state request Object
                        type: object
                        properties:
                            assignee:
                                type: string
                                example: 5e8a6de0db1031ac2e224e57
                                description: User id
                            state:
                                type: string
                                example: 5e8a6ddedb1031ac2e224dee
                                description: workflow State id
        responses:
            "200":
                description: 200 update of Medical Records state was successful
                content:
                    application/json:
                        schema:
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: state updated successfully
        security:
            - bearerAuth: []
    """
    return update_state_view(request, medical_record_id)


@update_workflow.route("/update-patient-state/<medical_record_id>", methods=[const.PUT])
def update_patient_state(medical_record_id: str) -> Response:
    """
    Add state new state history object to a medical record
    for specific patient during OCR process which does not require token.
    ---
    put:
        tags:
            - Medical Records
        description: Add state new state history object to a medical record.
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
                        title: Update state request Object
                        type: object
                        properties:
                            assignee:
                                type: string
                                example: 5e8a6de0db1031ac2e224e57
                                description: User id
                            state:
                                type: string
                                example: 5e8a6ddedb1031ac2e224dee
                                description: workflow State id
        responses:
            "200":
                description: 200 update of Medical Records state was successful
                content:
                    application/json:
                        schema:
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: state updated successfully
        security: []
    """
    return update_state_view(request, medical_record_id)


@update_workflow.route("/update-comments/<medical_record_id>", methods=[const.PUT])
@jwt_required
def update_comment(medical_record_id: str) -> Response:
    """
    Update comment on medical record.
    ---
    put:
        tags:
            - Medical Records
        description: Update comment on medical record.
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
                        title: Update comment request Object
                        type: object
                        properties:
                            comments:
                                type: string
                                example: I have a question about this medical record!
                                description: comment to leave on medical record
        responses:
            "200":
                description: 200 update of Medical Records comment was successful
                content:
                    application/json:
                        schema:
                            title: Update state response Object
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: comment updated successfully
        security:
            - bearerAuth: []
    """
    return update_comment_view(request, medical_record_id)


@update_workflow.route("/time-to-review/<medical_record_id>", methods=[const.PATCH])
@jwt_required
def update_time_to_review(medical_record_id: str):
    """
    Add time taken by reviewer to Medical Record History.
    ---
    patch:
        tags:
            - Medical Records
        description: Add time taken by reviewer to Medical Record History.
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
                        title: Update time to review request Object
                        type: object
                        properties:
                            userId:
                                type: string
                                example: 5e8a6de0db1031ac2e224e57
                            time:
                                type: string
                                example: 44(seconds)
                                description: Time in seconds it took to review medical record
        responses:
            "200":
                description: 200 update of Medical Records comment was successful
                content:
                    application/json:
                        schema:
                            title: Update state response Object
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: time to review added successfully
        security:
            - bearerAuth: []
    """
    return update_time_to_review_view(request, medical_record_id)
