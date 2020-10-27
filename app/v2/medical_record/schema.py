# -*- coding: utf-8 -*-
"""v2.batch.schema.py

This module contains the schemas for the applications api layer.
"""
from marshmallow import fields

from v2.schema import must_not_be_blank, CamelCaseSchema, must_be_int


# API Schemas
class MedicalRecord(CamelCaseSchema):
    """MedicalRecord Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    medical_record_name = fields.Str(required=True, validate=must_not_be_blank)
    s3_url = fields.Str(required=True, validate=must_not_be_blank)
    batch_id = fields.Str(required=True, validate=must_not_be_blank)
    record_content = fields.List(
        fields.Str(required=True, validate=must_not_be_blank),
        required=False
    )
    comment = fields.Str(required=False)
    total_pages = fields.Int(required=False)


class APIAddMedicalRecordRequestSchema(CamelCaseSchema):
    """Add MedicalRecord Request Schema"""
    medical_record_name = fields.Str(required=True, validate=must_not_be_blank)
    s3_url = fields.Str(required=True, validate=must_not_be_blank)
    batch_id = fields.Str(required=True, validate=must_not_be_blank)
    record_content = fields.List(
        fields.Str(required=True, validate=must_not_be_blank),
        required=False
    )


class APIAddMedicalRecordResponseSchema(MedicalRecord):
    """Add MedicalRecord Response Schema"""


class APIUpdateMedicalRecordRequestSchema(CamelCaseSchema):
    """Update MedicalRecord Request Schema"""
    comment = fields.Str(required=False)
    record_content = fields.List(
        fields.Str(required=True, validate=must_not_be_blank),
        required=False
    )


class APIUpdateMedicalRecordResponseSchema(CamelCaseSchema):
    """Update MedicalRecord Response Schema"""
    _id = fields.Str(required=True)


class APIListOfMedicalRecordResponseSchema(CamelCaseSchema):
    """List of MedicalRecords"""
    medical_records = fields.List(fields.Nested(MedicalRecord), required=True)
