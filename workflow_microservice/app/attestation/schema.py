# -*- coding: utf-8 -*-
"""app.attestation.schema.py

This module contains the schemas for the different application layers.
"""
from marshmallow import fields
from app.encounter.schema import Label
from app.schema import must_not_be_blank, CamelCaseSchema


class Attestation(CamelCaseSchema):
    """Encounter Attestation Schema"""
    user_id = fields.Str(required=True, validate=must_not_be_blank)
    phase = fields.Str(required=True, validate=must_not_be_blank)
    labels = fields.List(fields.Nested(Label), required=True)
    comment = fields.Str()
    reason = fields.Str()
    details = fields.Dict(required=False, default=None)


# API Schemas
class APICreateAttestationRequest(CamelCaseSchema):
    """Create Attestation"""
    user_id = fields.Str(required=True, validate=must_not_be_blank)
    entity_id = fields.Str(required=True, validate=must_not_be_blank)
    attestation_type = fields.Str(required=True, validate=must_not_be_blank)
    phase = fields.Str(required=True, validate=must_not_be_blank)


class APICreateMissingEntityAttestationRequest(CamelCaseSchema):
    """Create Attestation"""
    user_id = fields.Str(required=True, validate=must_not_be_blank)
    entity_id = fields.Str(required=True, validate=must_not_be_blank)
    phase = fields.Str(required=True, validate=must_not_be_blank)
    comment = fields.Str(required=True, validate=must_not_be_blank)
    reason = fields.Str(required=False)


class APIListOfAttestationResponse(CamelCaseSchema):
    """List of Attestation Response"""
    attestation = fields.List(fields.Nested(Attestation, required=True))


class APIListOfAttestationIDsResponse(CamelCaseSchema):
    """List of Attestation Response"""
    attestation = fields.List(fields.Str(required=True, validate=must_not_be_blank))


class APIGetEscalationAttestationRequest(CamelCaseSchema):
    """Create Attestation"""
    attestation_type = fields.Str(required=True, validate=must_not_be_blank)
    phase = fields.Str(required=True, validate=must_not_be_blank)
