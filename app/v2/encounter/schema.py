# -*- coding: utf-8 -*-
"""v2.encounter.schema.py

This module contains the schemas for the different application layers.
"""
from marshmallow import Schema, fields, ValidationError


# Custom validator
def must_not_be_blank(data):
    """Validates data is not a falsy value"""
    if not data:
        raise ValidationError("Data not provided.")


def camel_case(_str):
    """camelCase to snake_case"""
    parts = iter(_str.split("_"))
    return next(parts) + "".join(i.title() for i in parts)


class CamelCaseSchema(Schema):
    """Schema that uses camel-case for its external representation and snake-case for its internal
    representation.
    """

    def on_bind_field(self, field_name, field_obj):
        field_obj.data_key = camel_case(field_obj.data_key or field_name)


# API Schemas
class LabelLocation(CamelCaseSchema):
    """Encounter Label Location Schema"""
    page_id = fields.Str(required=True, validate=must_not_be_blank)
    start_idx = fields.Int(required=True)
    end_idx = fields.Int(required=True)


class Label(CamelCaseSchema):
    """Encounter Label Schema"""
    label_id = fields.Str(required=True, validate=must_not_be_blank)
    locations = fields.List(fields.Nested(LabelLocation), required=True)
    is_valid = fields.Boolean(default=False)


class Attestation(CamelCaseSchema):
    """Encounter Attestation Schema"""
    user_id = fields.Str(required=True, validate=must_not_be_blank)
    phase = fields.Str(required=True, validate=must_not_be_blank)
    labels = fields.List(fields.Nested(Label), required=True)
    is_valid = fields.Boolean(default=False)
    created_at = fields.DateTime()


class Position(CamelCaseSchema):
    """Encounter Position Schema"""
    start_page = fields.Nested(Label, required=True)
    end_page = fields.Nested(Label, required=True)


class Encounter(CamelCaseSchema):
    """Encounter Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    medical_record_id = fields.Str(required=True, validate=must_not_be_blank)
    positions = fields.Nested(Position, required=True)
    is_valid = fields.Boolean(default=False)
    vr_recognition_labels = fields.List(fields.Nested(Label))
    vr_attestations = fields.List(fields.Nested(Attestation))
    icd_recognition_labels = fields.List(fields.Nested(Label))
    icd_attestations = fields.List(fields.Nested(Attestation))


class ListOfEncounters(CamelCaseSchema):
    """List of Encounters Schema"""
    encounters = fields.List(fields.Nested(Encounter), required=True)


class PositionRequestSchema(CamelCaseSchema):
    page_id = fields.Str(required=True, validate=must_not_be_blank)
    start_idx = fields.Integer(required=True)
    end_idx = fields.Integer(required=True)


class APIAddEncounterRequestSchema(CamelCaseSchema):
    """Schema used to validate a create encounter request"""
    medical_record_id = fields.Str(required=True, validate=must_not_be_blank)
    encounter_start_page = fields.Nested(PositionRequestSchema)
    encounter_end_page = fields.Nested(PositionRequestSchema)
    vr_recognition_labels = fields.List(fields.Nested(Label))


class APIIsEncounterValidRequestSchema(CamelCaseSchema):
    """Schema used to validate a is encounter valid request"""
    is_valid = fields.Boolean(required=True)
    label_id = fields.Str(required=False)


class ListOfEncounters(CamelCaseSchema):
    """List of Encounters Schema"""
    encounters = fields.List(fields.Nested(Encounter), required=True)
