# -*- coding: utf-8 -*-
"""app.batch.schema.py

This module contains the schemas for the applications api layer.
"""
from marshmallow import fields

from app.schema import (
    must_not_be_blank,
    CamelCaseSchema,
    must_be_int,
    PaginationResponseSchema,
    PaginationRequestSchema,
    SearchRequestSchema,
)


# API Schemas
class Metadata(CamelCaseSchema):
    """Metadata Schema"""
    total_pdf = fields.Int(required=True)
    total_page = fields.Int(required=True)
    mean_page = fields.Float(required=False)
    min_page = fields.Int(required=False)
    max_page = fields.Int(required=False)
    detail = fields.Dict(required=False)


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
    metadata = fields.Nested(Metadata,required=False)
    time_stamp = fields.DateTime(default=None)
    state_id = fields.Str(required=False)


class APIAddBatchRequestSchema(CamelCaseSchema):
    """Add Batch Request Schema"""
    year = fields.Int(required=True, validate=must_be_int)
    plan = fields.Str(required=True, validate=must_not_be_blank)
    provider = fields.Str(required=True, validate=must_not_be_blank)
    customer = fields.Str(required=True, validate=must_not_be_blank)
    priority = fields.Str(required=False, validate=must_not_be_blank)
    type = fields.Str(required=False)


class APIUpdateBatchRequestSchema(CamelCaseSchema):
    """Update Batch Request Schema"""
    priority = fields.Str(required=False, validate=must_not_be_blank)
    metadata = fields.Nested(Metadata,required=False)

class APIUpdateBatchResponseSchema(CamelCaseSchema):
    """Update Batch Response Schema"""
    _id = fields.Str(required=True)


class APIAddBatchResponseSchema(Batch):
    """Add Batch Response Schema"""


class APIGetBatchesResponseSchema(PaginationResponseSchema):
    """Add Batch Response Schema"""
    batches = fields.List(fields.Nested(Batch, required=True))
