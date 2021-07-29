from marshmallow import fields

from app.schema import CamelCaseSchema, must_not_be_blank



class LabelPositionLocationSchema(CamelCaseSchema):
    """Encounter Label Location Schema"""
    page_id = fields.Str(required=True, validate=must_not_be_blank)
    start_idx = fields.Int(required=True)
    end_idx = fields.Int(required=True)
    value = fields.Str(required=False, allow_none=True)
    created_by = fields.Str(default=None)
    deleted = fields.Boolean(default=False)
    time_stamp = fields.DateTime(default=None)


class LabelPositionSchema(CamelCaseSchema):
    """LabelPosition Response Schema"""
    _id = fields.Str(required=True, validate=must_not_be_blank)
    medical_record_id = fields.Str(required=True, validate=must_not_be_blank)
    encounter_id = fields.Str(required=True, validate=must_not_be_blank)
    label_id = fields.Str(required=True, validate=must_not_be_blank)
    label_name = fields.Str(default=None) # only return if specified in request
    service = fields.Str(required=True, validate=must_not_be_blank)
    locations = fields.List(fields.Nested(LabelPositionLocationSchema), required=True)
    is_valid = fields.Str(default=None)
    deleted = fields.Boolean(default=False)
    boundary = fields.Str(default=None)
    time_stamp = fields.DateTime(default=None)
    description = fields.Str(default=None)
    plan = fields.Str(default=None)
    cc = fields.Str(default=None)
    v21 = fields.Str(default=None)
    v22 = fields.Str(default=None)
    v23 = fields.Str(default=None)
    v24 = fields.Str(default=None)
    v05 = fields.Str(default=None)


class LabelPositionsResponse(CamelCaseSchema):
    label_positions = fields.List(fields.Nested(LabelPositionSchema, required=True))


class LabelPositionRequestSchema(CamelCaseSchema):
    """LabelPosition Request Schema"""
    include_label_name = fields.Boolean(default=False)
    service = fields.Str(default=None)
    exclude_boundary = fields.Boolean(default=False)


class AnnotationsRequestSchema(CamelCaseSchema):
    """LabelPosition Request Schema"""
    service = fields.Str(default=None)
    boundaries_only = fields.Boolean(default=False)
    valid_only = fields.Boolean(default=False)


class AnnotationsResponseSchema(CamelCaseSchema):
    """Annotation Response Schema"""
    annotations = fields.Dict(required=True)


class ViewNextRequestSchema(CamelCaseSchema):
    """ViewNext Request Schema"""
    encounter_id = fields.Str(required=True)
    label_id = fields.Str(required=True)


class ValidLabelResponseSchema(CamelCaseSchema):
    """Annotation Response Schema"""
    valid_label = fields.Boolean(required=True)


class DeleteAllLabelLocationsRequestSchema(CamelCaseSchema):
    """ViewNext Request Schema"""
    encounter_id = fields.Str(required=True)
    label_id = fields.Str(required=True)
    user_id = fields.Str(required=True)
    reason = fields.Str(required=True)
    comment = fields.Str(required=True)
