# -*- coding: utf-8 -*-
"""app.medical_record.schema.py

This module contains the schemas for the applications api layer.
"""
from marshmallow import fields, validate

from app.schema import (
    must_not_be_blank,
    CamelCaseSchema,
    PaginationRequestSchema,
    SearchRequestSchema,
    PaginationResponseSchema
)


# API Schemas
class Error(CamelCaseSchema):
    """Illegible MR Error Schema"""
    error_pages = fields.Str(required=True, validate=must_not_be_blank)
    total_pages = fields.Int(required=True)
    rationale = fields.Str(required=True, validate=must_not_be_blank)
    error_ratio = fields.Float(required=True)


class Comment(CamelCaseSchema):
    """Comment Schema"""
    user_id: str = fields.Str(required=True, validate=must_not_be_blank)
    comment: str = fields.Str(required=True, validate=must_not_be_blank)
    type: str = fields.Str(default=None)


class MedicalRecord(CamelCaseSchema):
    """MedicalRecord Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    medical_record_name = fields.Str(required=True, validate=must_not_be_blank)
    file_name = fields.Str(required=True, validate=must_not_be_blank)
    s3_url = fields.Str(required=True, validate=must_not_be_blank)
    batch_id = fields.Str(required=True, validate=must_not_be_blank)
    record_content = fields.List(
        fields.Str(required=True, validate=must_not_be_blank),
        required=False
    )
    comment = fields.Nested(Comment, required=True)
    total_pages = fields.Int(required=False)
    assignee = fields.Str()
    state_id = fields.Str()
    assigned_id = fields.Str()
    year = fields.Str()
    plan = fields.Str()
    type = fields.Str()
    priority = fields.Str()
    reject = fields.Boolean(required=False, default=False)
    error = fields.Nested(Error, required=False)
    confidence_score = fields.Float(required=False)
    date_assigned = fields.DateTime(required=False, default=None)
    time_stamp = fields.DateTime(required=False, default=None)


class APIAddMedicalRecordRequestSchema(CamelCaseSchema):
    """Add MedicalRecord Request Schema"""
    file_name = fields.Str(required=True, validate=must_not_be_blank)
    s3_url = fields.Str(required=True, validate=must_not_be_blank)
    batch_id = fields.Str(required=True, validate=must_not_be_blank)
    total_pages = fields.Int(required=True)


class APIAddMedicalRecordResponseSchema(MedicalRecord):
    """Add MedicalRecord Response Schema"""


class APIUpdateMedicalRecordRequestSchema(CamelCaseSchema):
    """Update MedicalRecord Request Schema"""
    priority = fields.Str(required=False)
    comment = fields.Dict(required=False, allow_none=True)
    reject = fields.Boolean(required=False)
    error = fields.Nested(Error,required=False)
    confidence_score = fields.Float(required=False)
    state_id = fields.Str(required=False)
    assigned_id = fields.Str(required=False)


class APIUpdateMedicalRecordResponseSchema(CamelCaseSchema):
    """Update MedicalRecord Response Schema"""
    _id = fields.Str(required=True)


class APIListOfMedicalRecordResponseSchema(CamelCaseSchema):
    """List of MedicalRecords"""
    medical_records = fields.List(fields.Nested(MedicalRecord), required=True)


class APISignedURLResponseSchema(CamelCaseSchema):
    """List of MedicalRecords"""
    url = fields.Str(required=True, validate=must_not_be_blank)


class APIGetMedicalRecordsAssignedToUserResponseSchema(PaginationResponseSchema):
    """Get MedicalRecord Assigned to User Response Schema"""
    medical_records = fields.List(fields.Nested(MedicalRecord), required=True)


class APIReinstateMedicalRecordRequestSchema(CamelCaseSchema):
    """Reinstate Medical Record Request"""
    user_id = fields.Str(required=True)
    comment = fields.Str(required=True, validate=validate.Length(min=1),)
    assigned_to_id = fields.Str(allow_none=True)
    soft_reject = fields.Bool()


class APIMedicalRecordResponseSchema(CamelCaseSchema):
    """Reinstate Medical Record Response"""
    medical_record = fields.Nested(MedicalRecord, required=True)


# API Parameters
class APIGetWorkflowMedicalRecordQuery(PaginationRequestSchema, SearchRequestSchema):
    """Get Medical Record Query Parameter"""
    status: str = fields.Str(default=None)
