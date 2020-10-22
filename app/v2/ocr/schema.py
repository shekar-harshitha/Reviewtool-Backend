# -*- coding: utf-8 -*-
"""v2.ocr.schema.py

This module contains the schemas for the different application layers related to OCR.
"""
from marshmallow import fields

from v2.schema import must_not_be_blank, CamelCaseSchema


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
