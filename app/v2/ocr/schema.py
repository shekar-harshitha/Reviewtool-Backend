# -*- coding: utf-8 -*-
"""v2.ocr.schema.py

This module contains the schemas for the different application layers related to OCR.
"""
from marshmallow import Schema, fields, ValidationError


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
    representation."""

    def on_bind_field(self, field_name, field_obj):
        field_obj.data_key = camel_case(field_obj.data_key or field_name)


class OCRPageSchema(CamelCaseSchema):
    """OCRPage Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    content = fields.Str(required=True, validate=must_not_be_blank)
    medical_record_id = fields.Str(required=True, validate=must_not_be_blank)
    page_number = fields.Int(required=True)
    time_stamp = fields.DateTime(required=True)


class ListOfOCRPageSchema(CamelCaseSchema):
    """List of OCRPages Schema"""
    pages = fields.List(fields.Nested(OCRPageSchema), required=True)
