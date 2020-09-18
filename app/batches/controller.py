# -*- coding: utf-8 -*-
"""batches.controller.py

This module handles the api layer for all batch CRUD methods.
"""
from flask import request, Blueprint
from manage import admin_required
from flask_jwt_extended import jwt_required
import constants as const
from batches.views import (
    get_batches_response,
    get_batch_response,
    update_batch_response
)


batches = Blueprint(
    "batches", __name__, template_folder="templates", static_folder="staticfiles"
)


@batches.route("/get-batches", methods=[const.GET])
@jwt_required
@admin_required
def get_batches():
    """
    Get all the batches as a list of batches.
    Only Accessible from Admin type user.
    ---
    get:
        tags:
            - Batch
        description: Get all the batches and return them as a list of batches.
            Only Accessible from Admin type user.
        parameters: []
        responses:
            "200":
                description: 200 get batches was successful
                content:
                    application/json:
                        schema:
                            title: List Of Batches
                            type: array
                            items:
                                title: Batch Object
                                type: object
                                properties:
                                    _id:
                                        type: string
                                        example: 5f46bb88a62f8f0cfbd7d69d
                                    batch_name:
                                        type: string
                                        example: customer_plan_year_provider
                                    received_at:
                                        type: string
                                        example: '04/05/2020, 23:46'
                                    total_charts:
                                        type: integer
                                        example: '9'
                                    total_pages:
                                        type: integer
                                        example: '169'
                                    priority:
                                        type: string
                                        example: High
                                        enum:
                                            - High
                                            - Medium
                                            - Low
                                    type:
                                        type: string
                                        example: HCC
                                    status:
                                        type: string
                                        example: '-'

        security:
            - bearerAuth: []
    """
    return get_batches_response()


@batches.route("/get-batch/<batch_id>", methods=[const.GET])
@jwt_required
@admin_required
def get_batch(batch_id: str):
    """
    Get a batch by id.
    Only Accessible from Admin type user.
    ---
    get:
        tags:
            - Batch
        description: Get a batch by id.
            Only Accessible from Admin type user.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: 200 get batches was successful
                content:
                    application/json:
                        schema:
                            title: List Of Batches
                            type: array
                            items:
                                title: Batch Object
                                type: object
                                properties:
                                    _id:
                                        type: string
                                        example: 5f46bb88a62f8f0cfbd7d69d
                                    batch_name:
                                        type: string
                                        example: customer_plan_year_provider
                                    received_at:
                                        type: string
                                        example: 04/05/2020, 23:46
                                    total_charts:
                                        type: integer
                                        example: 9
                                    total_pages:
                                        type: integer
                                        example: 169
                                    priority:
                                        type: string
                                        example: High
                                        enum:
                                            - High
                                            - Medium
                                            - Low
                                    type:
                                        type: string
                                        example: HCC
                                    status:
                                        type: string
                                        example: '-'
        security:
            - bearerAuth: []
    """
    return get_batch_response(batch_id)


@batches.route("/edit-batch", methods=[const.PUT])
@jwt_required
@admin_required
def update_batch() -> (str, int):
    """
    Update batch by batch id.
    Accepts a list of Objects to update identified by batch_id.
    editable fields ['type', 'priority']
    Only Accessible from Admin type user.
    ---
    put:
        tags:
            - Batch
        description: Update batch by batch id.
            Accepts a list of Objects to update identified by batch_id.
            editable fields ['type', 'priority']
            Only Accessible from Admin type user.
        requestBody:
            description: Update user values
            content:
                application/json:
                    schema:
                        title: Edit Batch Request Object
                        type: object
                        properties:
                            batch_id:
                                type: string
                                example: 5e188c27d623dcebb059fd80
                            type:
                                type: string
                                example: HCC
                                enum:
                                    - HCC
                                    - RXHCC
                                    - Commercial
                            priority:
                                type: string
                                example: High
                                enum:
                                    - High
                                    - Medium
                                    - Low
        responses:
            "200":
                description: 200 get batches was successful
                content:
                    application/json:
                        schema:
                            title: List Of Batches
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: updatedExisting
        security:
            - bearerAuth: []
    """
    return update_batch_response(request)
