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
    """comel-case to snake-case"""
    parts = iter(_str.split("_"))
    return next(parts) + "".join(i.title() for i in parts)


class CamelCaseSchema(Schema):
    """Schema that uses camel-case for its external representation and snake-case for its internal
    representation.
    """

    def on_bind_field(self, field_name, field_obj):
        field_obj.data_key = camel_case(field_obj.data_key or field_name)


# API Schemas
class LabelLocation(Schema):
    """Encounter Label Location Schema"""
    page_id = fields.Str(required=True, validate=must_not_be_blank)
    start_idx = fields.Int(required=True)
    end_idx = fields.Int(required=True)


class Label(Schema):
    """Encounter Label Schema"""
    label_id = fields.Str(required=True, validate=must_not_be_blank)
    locations = fields.List(fields.Nested(LabelLocation), required=True)
    name = fields.Str(required=False)  # TODO: 23210 remove
    description = fields.Str(required=False)  # TODO: 23210 remove


class Attestation(Schema):
    """Encounter Attestation Schema"""
    user_id = fields.Str(required=True, validate=must_not_be_blank)
    phase = fields.Str(required=True, validate=must_not_be_blank)
    labels = fields.List(fields.Nested(LabelLocation))
    created_at = fields.DateTime()


class Position(Schema):
    """Encounter Position Schema"""
    start_page_id = fields.Str(required=True, validate=must_not_be_blank)
    end_page_id = fields.Str(required=True, validate=must_not_be_blank)


class Encounter(Schema):
    """Encounter Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    medical_record_id = fields.Str(required=True, validate=must_not_be_blank)
    positions = fields.Nested(Position, required=True, validate=must_not_be_blank)
    vr_recognition_labels = fields.List(fields.Nested(Label))
    vr_attestations = fields.List(fields.Nested(Attestation))
    icd_recognition_labels = fields.List(fields.Nested(Label))
    icd_attestations = fields.List(fields.Nested(Attestation))


class ListOfEncounters(Schema):
    """List of Encounters Schema"""
    encounters = fields.List(fields.Nested(Encounter), required=True)


class APIAddEncounterRequestSchema(CamelCaseSchema):
    """Schema used to validate an incoming create encounter api request"""
    medical_record_id = fields.Str(required=True, validate=must_not_be_blank)
    encounter_start_page_id = fields.Str(required=True, validate=must_not_be_blank)
    encounter_end_page_id = fields.Str(required=True, validate=must_not_be_blank)
    vr_recognition_labels = fields.List(fields.Nested(Label), required=False)


class ListOfEncounters(Schema):
    """List of Encounters Schema"""
    encounters = fields.List(fields.Nested(Encounter), required=True)
