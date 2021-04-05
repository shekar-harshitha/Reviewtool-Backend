# -*- coding: utf-8 -*-
"""app.batch_status.schema.py

This module contains the schemas for the applications api layer.
"""
from marshmallow import fields

from app.schema import must_not_be_blank, CamelCaseSchema


class BatchStateHistory(CamelCaseSchema):
    """Batch State History Object"""
    state = fields.Str(required=True, validate=must_not_be_blank)


class BatchStatus(CamelCaseSchema):
    """Batch Status Object"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    encounter_id = fields.Str(required=True, validate=must_not_be_blank)
    state_history = fields.List(fields.Nested(BatchStateHistory))


# API Schemas
class APIUpdateBatchStatusRequestSchema(CamelCaseSchema):
    """Add or Update Batch Request Schema"""
    workflow_id = fields.Str(required=True, validate=must_not_be_blank)
    entity_id = fields.Str(required=True, validate=must_not_be_blank)


class APIUpdateBatchStatusResponseSchema(CamelCaseSchema):
    """Add or Update Batch Response Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)


class APIGetBatchStatusResponseSchema(CamelCaseSchema):
    """Add or Get Batch Response Schema"""
    batch_status = fields.Nested(BatchStatus, required=True)
