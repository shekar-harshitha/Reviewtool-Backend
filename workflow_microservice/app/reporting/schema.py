# -*- coding: utf-8 -*-
"""app.reporting.schema.py

This module contains the schemas for the applications api layer.
"""
from marshmallow import fields

from app.schema import must_not_be_blank, CamelCaseSchema


class ReportEntry(CamelCaseSchema):
    """Report Collection document"""
    _id: str = fields.Str(required=False)
    encounter_id: str = fields.Str(required=True, validate=must_not_be_blank)
    batch_id: str = fields.Str(required=False)
    medical_record_id: str = fields.Str(required=False)
    status: str = fields.Str(required=True, validate=must_not_be_blank)
    # output report meta data
    # VR data
    file_name: str = fields.Str(required=False)
    page_count: str = fields.Str(required=False)
    patient_name: str = fields.Str(required=False)
    patient_name_page: str = fields.Str(required=False)
    patient_name_matches: str = fields.Str(required=False, allow_none=True)
    patient_date_of_birth: str = fields.Str(required=False)
    patient_date_of_birth_page: str = fields.Str(required=False)
    patient_date_of_birth_matches: str = fields.Str(required=False, allow_none=True)
    patient_provider_name: str = fields.Str(required=False)
    patient_provider_name_page: str = fields.Str(required=False)
    patient_provider_credential: str = fields.Str(required=False)
    patient_provider_credential_page: str = fields.Str(required=False)
    patient_provider_credential_matches: str = fields.Str(required=False, allow_none=True)
    patient_provider_signature: str = fields.Str(required=False)
    patient_provider_signature_page: str = fields.Str(required=False)
    patient_provider_signature_present: str = fields.Str(required=False, allow_none=True)
    patient_dos: str = fields.Str(required=False)
    patient_dos_page: str = fields.Str(required=False)
    # ICD data
    hcc_found: bool = fields.Bool(required=False)
    icd_code: str = fields.Str(required=False)
    icd_code_page: str = fields.Str(required=False)
    hhs_cc: str = fields.Str(required=False)
    plan: str = fields.Str(required=False)
    hcc_v21: str = fields.Str(required=False)
    hcc_v22: str = fields.Str(required=False)
    hcc_v23: str = fields.Str(required=False)
    hcc_v24: str = fields.Str(required=False)
    hcc_v05: str = fields.Str(required=False)
    # Reject Report
    reason: str = fields.Str(required=False)
    # shared
    submitted: str = fields.Bool(default=None)
    validated: bool = fields.Bool(default=False)


class VRReportEntry(CamelCaseSchema):
    """VR Report Collection document"""
    _id: str = fields.Str(required=False)
    encounter_id: str = fields.Str(required=True, validate=must_not_be_blank)
    batch_id: str = fields.Str(required=False)
    medical_record_id: str = fields.Str(required=False)
    status: str = fields.Str(required=True, validate=must_not_be_blank)
    # output report meta data
    file_name: str = fields.Str(required=False)
    page_count: str = fields.Str(required=False)
    patient_name: str = fields.Str(required=False)
    patient_name_page: str = fields.Str(required=False)
    patient_name_matches: str = fields.Str(required=False, allow_none=True)
    patient_date_of_birth: str = fields.Str(required=False)
    patient_date_of_birth_page: str = fields.Str(required=False)
    patient_date_of_birth_matches: str = fields.Str(required=False, allow_none=True)
    patient_provider_name: str = fields.Str(required=False)
    patient_provider_name_page: str = fields.Str(required=False)
    patient_provider_credential: str = fields.Str(required=False)
    patient_provider_credential_page: str = fields.Str(required=False)
    patient_provider_credential_matches: str = fields.Str(required=False, allow_none=True)
    patient_provider_signature: str = fields.Str(required=False)
    patient_provider_signature_page: str = fields.Str(required=False)
    patient_provider_signature_present: str = fields.Str(required=False, allow_none=True)
    patient_dos: str = fields.Str(required=False)
    patient_dos_page: str = fields.Str(required=False)


class ICDReportEntry(CamelCaseSchema):
    """Report Collection document"""
    _id: str = fields.Str(required=False)
    encounter_id: str = fields.Str(required=True, validate=must_not_be_blank)
    batch_id: str = fields.Str(required=False)
    medical_record_id: str = fields.Str(required=False)
    status: str = fields.Str(required=True, validate=must_not_be_blank)
    # output report meta data
    hcc_found: bool = fields.Bool(required=False)
    icd_code: str = fields.Str(required=False)
    icd_code_page: str = fields.Str(required=False)
    plan: str = fields.Str(required=False)
    hhs_cc: str = fields.Str(required=False)
    hcc_v21: str = fields.Str(required=False)
    hcc_v22: str = fields.Str(required=False)
    hcc_v23: str = fields.Str(required=False)
    hcc_v24: str = fields.Str(required=False)
    hcc_v05: str = fields.Str(required=False)


class APISaveICDReportEntryRequest(ICDReportEntry):
    """Save ICD Report Entry Request"""


class APISaveICDReportEntryResponse(ICDReportEntry):
    """Save ICD Report Entry Response"""


class APISaveReportEntryRequest(ReportEntry):
    """Save Report Entry Request"""


class APISaveReportEntryResponse(ReportEntry):
    """Save Report Entry Response"""


class APIGetVRReportEntryResponse(VRReportEntry):
    """Get VR Report Entry Response"""


class APIDeletedReportEntryResponse(CamelCaseSchema):
    """Delete Report Entry Response"""
    message = "Success"


class APIGetReportEntryResponse(CamelCaseSchema):
    """Delete Report Entry Response"""
    report = fields.List(fields.Nested(ReportEntry))
    medical_record_count = fields.Int(required=True)
    is_complete = fields.Bool(required=True, default=False)
    reject_report_sent = fields.Bool(required=True, default=False)
    plan = fields.Str(required=True)


class APIGetRejectReportEntryResponse(CamelCaseSchema):
    """Reject Report Entry Response"""
    report = fields.List(fields.Nested(ReportEntry))
    medical_record_count = fields.Int(required=True)


class APIGetOutputReportEntryResponse(CamelCaseSchema):
    """Get Output Report Response"""
    report = fields.List(fields.Nested(ReportEntry))


class APIGetBatchesForReportRequestSchema(CamelCaseSchema):
    """Get reject report Schema"""
    report_type = fields.Str(required=True)
    status = fields.Str(default=None)


class APIPostReportForBatchRequestSchema(CamelCaseSchema):
    """Create Report for Batch"""
    report_type = fields.Str(required=True)


class AttestationDataForValidateMRSchema(CamelCaseSchema):
    """Create Attestation Data For Validate MR Schema"""
    attestation_type = fields.Str(required=True)
    phase = fields.Str(required=True)
    comment = fields.Str(required=True)
    reason = fields.Str(required=True)


class APIS3UploadSuccessResponseSchema(CamelCaseSchema):
    """Response for uploading File to S3"""
    response = 'Success'
