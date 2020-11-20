# -*- coding: utf-8 -*-
"""v2.encounter.schema.py

This module contains the schemas for the different application layers.
"""
from marshmallow import fields

from v2.schema import must_not_be_blank, CamelCaseSchema


# API Schemas
class LabelMetaData(CamelCaseSchema):
    """LabelMetaData Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    label = fields.Str(required=True, validate=must_not_be_blank)
    description = fields.Str(required=True, validate=must_not_be_blank)


class ListOfLabelMetaData(CamelCaseSchema):
    """List of LabelMetaData Schema"""
    labels = fields.List(fields.Nested(LabelMetaData, required=True))
