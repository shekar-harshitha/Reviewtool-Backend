# -*- coding: utf-8 -*-
"""v2.batch.schema.py

This module contains the schemas for the applications api layer.
"""
from marshmallow import fields

from v2.schema import must_not_be_blank, CamelCaseSchema, must_be_int


# API Schemas
class Batch(CamelCaseSchema):
    """Batch Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    year = fields.Int(required=True)
    plan = fields.Str(required=True, validate=must_not_be_blank)
    provider = fields.Str(required=True, validate=must_not_be_blank)
    customer = fields.Str(required=True, validate=must_not_be_blank)
    priority = fields.Str(required=True, validate=must_not_be_blank)
    batch_name = fields.Str(required=True, validate=must_not_be_blank)
    total_charts = fields.Int(required=False)
    total_pages = fields.Int(required=False)
    type = fields.Str(required=False)
    medical_records = fields.List(
        fields.Str(required=True, validate=must_not_be_blank),
        required=True
    )


class APIAddBatchRequestSchema(CamelCaseSchema):
    """Add Batch Request Schema"""
    year = fields.Int(required=True, validate=must_be_int)
    plan = fields.Str(required=True, validate=must_not_be_blank)
    provider = fields.Str(required=True, validate=must_not_be_blank)
    customer = fields.Str(required=True, validate=must_not_be_blank)
    priority = fields.Str(required=False, validate=must_not_be_blank)
    type = fields.Str(required=False)
    medical_records = fields.List(
        fields.Str(required=True, validate=must_not_be_blank),
        required=False
    )


class APIUpdateBatchRequestSchema(CamelCaseSchema):
    """Update Batch Request Schema"""
    priority = fields.Str(required=False, validate=must_not_be_blank)
    medical_records = fields.List(
        fields.Str(required=True, validate=must_not_be_blank),
        required=False
    )


class APIUpdateBatchResponseSchema(CamelCaseSchema):
    """Update Batch Response Schema"""
    _id = fields.Str(required=True)


class APIAddBatchResponseSchema(Batch):
    """Add Batch Response Schema"""


class APIGetBatchesResponseSchema(CamelCaseSchema):
    """Add Batch Response Schema"""
    batches = fields.List(fields.Nested(Batch, required=True))
