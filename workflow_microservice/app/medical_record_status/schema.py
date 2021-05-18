# -*- coding: utf-8 -*-
"""app.medical_record_status.schema.py

This module contains the schemas for the applications api layer.
"""
from marshmallow import fields

from app.schema import must_not_be_blank, CamelCaseSchema


# API Schemas
class APIUpdateMedicalRecordStatusRequestSchema(CamelCaseSchema):
    """Add MedicalRecord Request Schema"""
    entity_id = fields.Str(required=True, validate=must_not_be_blank)
    user_id = fields.Str(required=False, allow_none=True)
    # reason will only be viewed when status is Rejected
    reason: str = fields.Str(required=False)
    # OCR failure details should have fields: page_number and reason
    details: dict = fields.Dict(required=False)


class APIUpdateMedicalRecordStatusResponseSchema(CamelCaseSchema):
    """Add MedicalRecord Response Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)


class StateHistory(CamelCaseSchema):
    """MedicalRecordStatus Schema"""
    state = fields.Str(required=True)
    time_stamp = fields.DateTime(required=True)
    assignee = fields.Str(default=None)


class StateHistoriesResponseSchema(CamelCaseSchema):
    """Get MedicalRecord Response Schema"""
    state_history = fields.List(fields.Nested(StateHistory))


class WorkflowStatusFilterOptionsResponse(CamelCaseSchema):
    """Workflow status filter options response"""
    status = fields.Str(required=True)
    label = fields.Str(required=True)


class WorkflowStatesSchema(CamelCaseSchema):
    """List of workflow states"""
    workflow_state = fields.List(fields.Nested(WorkflowStatusFilterOptionsResponse))
