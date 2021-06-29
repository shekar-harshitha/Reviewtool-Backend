# -*- coding: utf-8 -*-
"""app.batch_status.controller.py

This module handles the api layer for all batch status CRUD methods.
"""
from dataclasses import asdict
from flask import request, Blueprint, Response, make_response
from flask_jwt_extended import jwt_required

from app.controller import controller_wrapper
from logger import BaseLogger
import constants as const
from app.label_position import constants as lp_const
from app.label_position.schema import (
    LabelPositionRequestSchema, LabelPositionsResponse, AnnotationsRequestSchema, AnnotationsResponseSchema,
    ViewNextRequestSchema, ValidLabelResponseSchema, DeleteAllLabelLocationsRequestSchema
)
from app.label_position.service import (
    get_label_positions, get_label_positions_by_medical_record_id, get_annotations_by_encounter_id,
    get_annotations_by_medical_record_id, view_next_label_location, delete_all_label_locations,
)
from app.label_position.constants import LABEL_POSITION, LABEL_POSITIONS

label_position = Blueprint(LABEL_POSITION, __name__)

logger = BaseLogger('Label Position Controller')


@label_position.route("/encounter-labels/<encounter_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Label Positions for Encounter', details=['encounter_id', 'service'])
def get_labels_positions_for_encounter(encounter_id) -> Response:
    """
    Get label positions for an encounter
    ---
    get:
        tags:
            - Label Position
        description: Get label positions for an encounter
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
            - name: service
              in: query
              schema:
                type: string
            - name: excludeBoundary
              in: query
              schema:
                type: boolean
            - name: includeLabelName
              in: query
              schema:
                type: boolean
        responses:
            "200":
                description: list of label positions for this encounter
                content:
                    application/json:
                        schema: LabelPositionsResponse
        security:
            - bearerAuth: []
    """
    request_schema = LabelPositionRequestSchema()
    response_schema = LabelPositionsResponse()
    validated_request = request_schema.load(request.values)
    include_label_names = validated_request.get('include_label_name')
    service = validated_request.get('service')
    exclude_boundary = validated_request.get('exclude_boundary')
    label_positions = get_label_positions(
        encounter_id=encounter_id,
        include_label_name=include_label_names,
        exclude_boundary=exclude_boundary,
        service=service
    )
    label_positions = [asdict(lp) for lp in label_positions]
    response_envelope = {lp_const.LABEL_POSITIONS: label_positions}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@label_position.route("/medical-record-labels/<medical_record_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(
    logger=logger,
    msg='Get Label Positions for Medical Record',
    details=['medical_record_id', 'service']
)
def get_labels_positions_for_medical_record(medical_record_id) -> Response:
    """
    Get label positions for an encounter
    ---
    get:
        tags:
            - Label Position
        description: Get label positions for an encounter
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: LabelPositionRequestSchema
        responses:
            "200":
                description: list of label positions for this encounter
                content:
                    application/json:
                        schema: LabelPositionsResponse
        security:
            - bearerAuth: []
    """
    request_schema = LabelPositionRequestSchema()
    response_schema = LabelPositionsResponse()
    validated_request = request_schema.load(request.values)
    include_label_names = validated_request.get('include_label_name')
    label_positions = get_label_positions_by_medical_record_id(
        medical_record_id=medical_record_id,
        include_label_name=include_label_names
    )
    label_positions = [asdict(lp) for lp in label_positions]
    response_envelope = {lp_const.LABEL_POSITIONS: label_positions}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@label_position.route("/encounter-annotations/<encounter_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Annotations for Encounter', details=['encounter_id', 'service'])
def get_annotations_for_encounter(encounter_id) -> Response:
    """
    Get annotations for an encounter
    ---
    get:
        tags:
            - Label Position
        description: Get annotations for an encounter
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
            - name: service
              in: query
              schema:
                type: string
            - name: validOnly
              in: query
              schema:
                type: boolean
        responses:
            "200":
                description: Annotations for this encounter
                content:
                    application/json:
                        schema: AnnotationsResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = AnnotationsRequestSchema()
    response_schema = AnnotationsResponseSchema()
    validated_request = request_schema.load(request.values)
    service = validated_request.get('service')
    valid_only = validated_request.get('valid_only')
    annotations = get_annotations_by_encounter_id(
        encounter_id=encounter_id,
        service=service,
        valid_only=valid_only,
    )
    response_envelope = {lp_const.ANNOTATIONS: annotations}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@label_position.route("/medical-record-annotations/<medical_record_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Annotations for Medical Record', details=['medical_record_id', 'service'])
def get_annotations_for_medical_record(medical_record_id) -> Response:
    """
    Get annotations for an medical_record_id
    ---
    get:
        tags:
            - Label Position
        description: Get annotations for a medical_record_id
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
            - name: service
              in: query
              schema:
                type: string
            - name: boundariesOnly
              in: query
              schema:
                type: boolean
            - name: validOnly
              in: query
              schema:
                type: boolean
        responses:
            "200":
                description: Annotations for this medical record
                content:
                    application/json:
                        schema: AnnotationsResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = AnnotationsRequestSchema()
    response_schema = AnnotationsResponseSchema()
    validated_request = request_schema.load(request.values)
    service = validated_request.get('service')
    boundaries_only = validated_request.get('boundaries_only')
    valid_only = validated_request.get('valid_only')
    annotations = get_annotations_by_medical_record_id(
        medical_record_id=medical_record_id,
        service=service,
        boundaries_only=boundaries_only,
        valid_only=valid_only,
    )
    response_envelope = {lp_const.ANNOTATIONS: annotations}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@label_position.route("/view-next-label-location/<encounter_id>/<label_id>", methods=[const.PUT])
@jwt_required
@controller_wrapper(
    logger=logger,
    msg='View Next Label Location for Label Position',
    details=['encounter_id', 'label_id']
)
def viewing_next_label_location(encounter_id, label_id) -> Response:
    """
    Views next valid label location, deleting 'top' label location
    ---
    put:
        tags:
            - Label Position
        description:
            Views next valid label location, deleting 'top' label location
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
            - name: label_id
              in: path
              schema:
                type: string
        responses:
            "200":
                description: whether there are more valid label locations
                content:
                    application/json:
                        schema: AnnotationsResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = ViewNextRequestSchema()
    response_schema = ValidLabelResponseSchema()
    validated_request = request_schema.load({
        "encounterId": encounter_id,
        "labelId": label_id
    })
    additional_locations = view_next_label_location(**validated_request)
    response_envelope = {'valid_label': additional_locations}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@label_position.route(
    "/delete-all-label-locations/<encounter_id>/<label_id>",
    methods=[const.PUT]
)
@jwt_required
@controller_wrapper(logger=logger, msg='Deleting All Label Locations', details=['encounter_id', 'label_id'])
def deleting_all_label_locations(encounter_id, label_id) -> Response:
    """
    Delete all label locations for a label
    ---
    put:
        tags:
            - Label Position
        description:
            Delete all label locations for a label
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
            - name: label_id
              in: path
              schema:
                type: string

        responses:
            "200":
                description: whether successful
                content:
                    application/json:
                        schema: bool
        security:
            - bearerAuth: []
    """
    request_schema = DeleteAllLabelLocationsRequestSchema()
    validated_request = request_schema.load({
        "encounterId": encounter_id,
        "labelId": label_id,
        **request.json,
    })
    delete_all_label_locations(**validated_request)
    return make_response({'success': True}, 200)


