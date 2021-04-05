# -*- coding: utf-8 -*-
"""app.encounter_status.schema.py

This module contains the schemas for the applications api layer.
"""
from marshmallow import fields

from app.schema import must_not_be_blank, CamelCaseSchema


class EncounterStateHistory(CamelCaseSchema):
    """Encounter State History Object"""
    state = fields.Str(required=True, validate=must_not_be_blank)


class EncounterStatus(CamelCaseSchema):
    """Encounter Status Object"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    encounter_id = fields.Str(required=True, validate=must_not_be_blank)
    state_history = fields.List(fields.Nested(EncounterStateHistory))


# API Schemas
class APIUpdateEncounterStatusRequestSchema(CamelCaseSchema):
    """Add or Update Encounter Request Schema"""
    workflow_id = fields.Str(required=True, validate=must_not_be_blank)
    entity_id = fields.Str(required=True, validate=must_not_be_blank)
    service = fields.Str(required=True, validate=must_not_be_blank)


class APIUpdateEncounterStatusResponseSchema(CamelCaseSchema):
    """Add or Update Encounter Response Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)


class APIGetEncounterStatusResponseSchema(CamelCaseSchema):
    """Add or Get Encounter Response Schema"""
    encounter_status = fields.Nested(EncounterStatus, required=True)
