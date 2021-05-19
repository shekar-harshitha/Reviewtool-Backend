# -*- coding: utf-8 -*-
"""app.ocr.schema.py

This module contains the schemas for the different application layers related to OCR.
"""
from marshmallow import fields

from app.schema import must_not_be_blank, CamelCaseSchema


class OCRPageSchema(CamelCaseSchema):
    """OCRPage Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    content = fields.Str(required=True, validate=must_not_be_blank)
    medical_record_id = fields.Str(required=True, validate=must_not_be_blank)
    page_number = fields.Int(required=True)
    start_idx = fields.Int(required=False, default=None)
    end_idx = fields.Int(required=False, default=None)


class ListOfOCRPageSchema(CamelCaseSchema):
    """List of OCRPages Schema"""
    pages = fields.List(fields.Nested(OCRPageSchema), required=True)


class APIAddOCRPageRequestSchema(CamelCaseSchema):
    """Api request for add ocr page"""
    content = fields.Str(required=True, validate=must_not_be_blank)
    medical_record_id = fields.Str(required=True, validate=must_not_be_blank)
    page_number = fields.Int(required=True)
    start_idx = fields.Int(required=False, default=None)
    end_idx = fields.Int(required=False, default=None)


class APIAddOCRPageResponseSchema(OCRPageSchema):
    """Api Response for add ocr page"""


class APIGetOCRPagesResponse(ListOfOCRPageSchema):
    """API Responds for Getting OCR Pages"""
