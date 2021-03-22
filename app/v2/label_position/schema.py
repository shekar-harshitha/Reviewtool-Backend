from marshmallow import fields

from v2.schema import CamelCaseSchema, must_not_be_blank


class LabelPositionLocation(CamelCaseSchema):
    """Encounter Label Location Schema"""
    page_id = fields.Str(required=True, validate=must_not_be_blank)
    start_idx = fields.Int(required=True)
    end_idx = fields.Int(required=True)
    value = fields.Str(required=False, allow_none=True)
    deleted = fields.Boolean(default=False)
    time_stamp = fields.DateTime(default=None)


class LabelPosition(CamelCaseSchema):
    """Encounter Label Schema"""
    encounter_id = fields.Str(required=True, validate=must_not_be_blank)
    label_id = fields.Str(required=True, validate=must_not_be_blank)
    service = fields.Str(required=True, validate=must_not_be_blank)
    locations = fields.List(fields.Nested(LabelPositionLocation), required=True)
    is_valid = fields.Str(default=None)
    deleted = fields.Boolean(default=False)
    boundary = fields.Str(default=None)
    time_stamp = fields.DateTime(default=None)


class LabelPositionBoundary(CamelCaseSchema):
    """Encounter Position Schema"""
    start_page = fields.Nested(LabelPosition, required=True)
    end_page = fields.Nested(LabelPosition, required=True)


class APIIsLabelPositionValidRequestSchema(CamelCaseSchema):
    """Schema used to validate an label position valid request"""
    label_id = fields.Str()
    is_valid = fields.Str()


class APIUpdateLabelPositionRequestSchema(CamelCaseSchema):
    """Update Encounter Label Request Schema"""
    service = fields.Str(required=True)
    labels_positions = fields.List(fields.Nested(LabelPosition))


class APIUpdateLabelPositionResponseSchema(CamelCaseSchema):
    """Update Label Position Response Schema"""
    _id = fields.Str(required=True)


class APIDeleteICDLabelPositionRequestSchema(CamelCaseSchema):
    """Delete ICD Label Position Request Schema"""
    user_id = fields.Str(required=True, validate=must_not_be_blank)
    reason = fields.Str(required=True, validate=must_not_be_blank)
    comment = fields.Str(required=True, validate=must_not_be_blank)


class APIDeleteICDLabelPositionResponseSchema(CamelCaseSchema):
    """Update Encounter's ICD Label Response Schema"""
    msg = "ICD Code Removed"


class APIPutICDLabelPositionRequestSchema(CamelCaseSchema):
    """Update Encounter's ICD Label Request Schema"""
    user_id = fields.Str(required=True, validate=must_not_be_blank)
    label_position = fields.Nested(LabelPosition, required=True)


class LabelPositionBoundaryResponse(CamelCaseSchema):
    """Encounter location Response schema"""
    label_position = fields.Nested(LabelPosition, required=True)


class APIDeleteICDLabelLocationRequestSchema(CamelCaseSchema):
    """ICD Location to delete"""
    label_position_location = fields.Nested(LabelPositionLocation)


class LabelPositionRequestSchema(CamelCaseSchema):
    """Schema used to validate a Position request"""
    page_id = fields.Str(required=True, validate=must_not_be_blank)
    start_idx = fields.Integer(required=True)
    end_idx = fields.Integer(required=True)