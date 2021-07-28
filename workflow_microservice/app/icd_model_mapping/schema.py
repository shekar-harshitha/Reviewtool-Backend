# -*- coding: utf-8 -*-
"""app.encounter.schema.py

This module contains the schemas for the different application layers.
"""
from marshmallow import fields

from app.schema import must_not_be_blank, CamelCaseSchema


# API Schemas
class ICDLabelMetaData(CamelCaseSchema):
    """ICD Label"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    icd_code = fields.Str(required=True, validate=must_not_be_blank)
    description = fields.Str(required=True, validate=must_not_be_blank)
    plan = fields.Str(required=True, validate=must_not_be_blank)
    cc = fields.Str(required=False)
    v21 = fields.Str(required=False)
    v22 = fields.Str(required=False)
    v23 = fields.Str(required=False)
    v24 = fields.Str(required=False)
    v05 = fields.Str(required=False)
    year = fields.Str(required=True, validate=must_not_be_blank)


class ICDLabelRequest(CamelCaseSchema):
    """ICD Label Request"""
    plan = fields.Str(required=True, validate=must_not_be_blank)
    year = fields.Str(required=True, validate=must_not_be_blank)
    _id = fields.Str(required=False)
    icd_code = fields.Str(required=False)
    description = fields.Str(required=False)


class ICDSingleLabelResponse(ICDLabelMetaData):
    """Single ICD Label Response"""
