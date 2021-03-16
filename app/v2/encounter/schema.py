# -*- coding: utf-8 -*-
"""v2.encounter.schema.py

This module contains the schemas for the different application layers.
"""
from marshmallow import fields

from v2.schema import must_not_be_blank, CamelCaseSchema


# API Schemas
class LabelLocation(CamelCaseSchema):
    """Encounter Label Location Schema"""
    page_id = fields.Str(required=True, validate=must_not_be_blank)
    start_idx = fields.Int(required=True)
    end_idx = fields.Int(required=True)
    value = fields.Str(required=False, allow_none=True)
    deleted = fields.Boolean(default=False)


class Label(CamelCaseSchema):
    """Encounter Label Schema"""
    label_id = fields.Str(required=True, validate=must_not_be_blank)
    locations = fields.List(fields.Nested(LabelLocation), required=True)
    is_valid = fields.Str(default=None)
    deleted = fields.Boolean(default=False)


class Attestation(CamelCaseSchema):
    """Encounter Attestation Schema"""
    user_id = fields.Str(required=True, validate=must_not_be_blank)
    phase = fields.Str(required=True, validate=must_not_be_blank)
    labels = fields.List(fields.Nested(Label), required=True)
    comment = fields.Str()
    reason = fields.Str()


class Position(CamelCaseSchema):
    """Encounter Position Schema"""
    start_page = fields.Nested(Label, required=True)
    end_page = fields.Nested(Label, required=True)


class VRDetails(CamelCaseSchema):
    """Encounter VR Details"""
    batch_id = fields.Str(required=False)
    medical_record_id = fields.Str(required=False)
    file_name = fields.Str(required=False)
    page_count = fields.Str(required=False)
    patient_name = fields.Str(required=False)
    patient_name_page = fields.Str(required=False)
    patient_date_of_birth = fields.Str(required=False)
    patient_date_of_birth_page = fields.Str(required=False)
    patient_provider_name = fields.Str(required=False)
    patient_provider_name_page = fields.Str(required=False)
    patient_provider_credential = fields.Str(required=False)
    patient_provider_credential_page = fields.Str(required=False)
    patient_provider_signature = fields.Str(required=False)
    patient_provider_signature_page = fields.Str(required=False)
    patient_dos = fields.Str(required=False)
    patient_dos_page = fields.Str(required=False)
    patient_name_matches = fields.Str(required=False, allow_none=True)
    patient_date_of_birth_matches = fields.Str(required=False, allow_none=True)
    patient_provider_credential_matches = fields.Str(required=False, allow_none=True)
    patient_provider_signature_present = fields.Str(required=False, allow_none=True)


class Encounter(CamelCaseSchema):
    """Encounter Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    medical_record_id = fields.Str(required=True, validate=must_not_be_blank)
    positions = fields.Nested(Position, required=True)
    is_valid = fields.Str(default=None)
    vr_recognition_labels = fields.List(fields.Nested(Label))
    vr_attestations = fields.List(fields.Nested(Attestation))
    icd_recognition_labels = fields.List(fields.Nested(Label))
    icd_attestations = fields.List(fields.Nested(Attestation))
    state_id = fields.Str(required=False)
    vr_details = fields.Nested(VRDetails, required=False)
    vr_report = fields.Nested(VRDetails, required=False)
    confidence_score = fields.Float(required=False)


class ListOfEncounters(CamelCaseSchema):
    """List of Encounters Schema"""
    encounters = fields.List(fields.Nested(Encounter), required=True)


class EncounterLocationResponse(CamelCaseSchema):
    """Encounter location Response schema"""
    label = fields.Nested(Label, required=True)


class PositionRequestSchema(CamelCaseSchema):
    """Schema used to validate a Position request"""
    page_id = fields.Str(required=True, validate=must_not_be_blank)
    start_idx = fields.Integer(required=True)
    end_idx = fields.Integer(required=True)


class APIAddEncounterRequestSchema(CamelCaseSchema):
    """Schema used to validate a create encounter request"""
    medical_record_id = fields.Str(required=True, validate=must_not_be_blank)
    confidence_score = fields.Float(required=False)
    vr_recognition_labels = fields.List(fields.Nested(Label), required=True)


class APIIsEncounterValidRequestSchema(CamelCaseSchema):
    """Schema used to validate an encounter valid request"""
    is_valid = fields.Str(required=True)


class APIIsEncounterLabelValidRequestSchema(CamelCaseSchema):
    """Schema used to validate an encounter label valid request"""
    label_id = fields.Str()
    is_valid = fields.Str()


class APIGetEncounterResponseSchema(CamelCaseSchema):
    """Update encounter Response Schema"""
    get_status = fields.Bool(default=False)
    get_details = fields.Bool(default=False)
    get_vr_report_data = fields.Bool(default=False)
    filter_non_valid = fields.Bool(default=False)


class APIUpdateEncounterResponseSchema(CamelCaseSchema):
    """Update encounter Response Schema"""
    _id = fields.Str(required=True)


class APIUpdateEncounterLabelRequestSchema(CamelCaseSchema):
    """Update Encounter Label Request Schema"""
    service = fields.Str(required=True)
    labels = fields.List(fields.Nested(Label))


class APIUpdateEncounterLabelResponseSchema(CamelCaseSchema):
    """Update Encounter Label Response Schema"""
    _id = fields.Str(required=True)


class APIDeleteICDLabelRequestSchema(CamelCaseSchema):
    """Delete Encounter's ICD Label Request Schema"""
    user_id = fields.Str(required=True, validate=must_not_be_blank)
    reason = fields.Str(required=True, validate=must_not_be_blank)
    comment = fields.Str(required=True, validate=must_not_be_blank)


class APIDeleteICDLabelLocationRequestSchema(CamelCaseSchema):
    """ICD Location to delete"""
    location = fields.Nested(LabelLocation)


class APIPutICDLabelRequestSchema(CamelCaseSchema):
    """Update Encounter's ICD Label Request Schema"""
    user_id = fields.Str(required=True, validate=must_not_be_blank)
    label = fields.Nested(Label, required=True)


class APIDeleteICDLabelResponseSchema(CamelCaseSchema):
    """Update Encounter's ICD Label Response Schema"""
    msg = "ICD Code Removed"
