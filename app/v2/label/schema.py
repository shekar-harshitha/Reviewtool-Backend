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
class LabelMetaData(CamelCaseSchema):
    """Label Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    label = fields.Str(required=True, validate=must_not_be_blank)
    description = fields.Str(required=True, validate=must_not_be_blank)
