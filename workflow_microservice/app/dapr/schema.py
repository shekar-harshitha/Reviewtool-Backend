# -*- coding: utf-8 -*-
"""app.dapr.schema.py

This module contains the schemas for the applications api layer.
"""
from marshmallow import fields

from app.schema import (
    must_not_be_blank,
    CamelCaseSchema,
    must_be_int,
)


class BatchTrainingDataRequestSchema(CamelCaseSchema):
    """Batch Training Data Request Schema"""
    batch_id = fields.Str(default=None)
    batch_name = fields.Str(default=None)
