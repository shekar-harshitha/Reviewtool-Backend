# -*- coding: utf-8 -*-
"""app.schema.py

This module contains the shared schemas for the applications api layer.
"""
from marshmallow import Schema, ValidationError, fields

from app.utils.general_utils.general_utils import snake_to_camel, camel_to_snake

ASCENDING = "asc"
PAGE_DEFAULT = 1
OFF_SET_DEFAULT = 10


# Custom validator
def must_be_int(data):
    """validates data is an integer"""
    if not isinstance(data, int):
        raise ValidationError("Data is not an Integer.")


def must_not_be_blank(data):
    """Validates data is not a falsy value"""
    if not data:
        raise ValidationError("Data not provided.")


class CamelCaseSchema(Schema):
    """Schema that uses camel-case for its external representation and snake-case for its internal
    representation.
    """

    def on_bind_field(self, field_name, field_obj):
        field_obj.data_key = snake_to_camel(field_obj.data_key or field_name)


class JWTAuthorizationSchema(Schema):
    """Header for JWT Authorization"""
    Authorization = fields.Str(required=True)


class PaginationRequestSchema(CamelCaseSchema):
    """API Pagination Request"""
    page = fields.Int(default=PAGE_DEFAULT, missing=PAGE_DEFAULT)
    off_set = fields.Int(default=OFF_SET_DEFAULT, missing=OFF_SET_DEFAULT)
    order = fields.Str(default=ASCENDING, missing=ASCENDING)
    order_by = fields.Str(default="", missing="")

    @classmethod
    def get_pagination_values(cls, values):
        """Get pagination values from the query params"""
        query_params = cls().load(values)
        return {
            "page": query_params.get("page"),
            "off_set": query_params.get("off_set"),
            "order": query_params.get("order"),
            "order_by": camel_to_snake(query_params.get("order_by")),
        }


class PaginationResponseSchema(CamelCaseSchema):
    """API Pagination Response"""
    page = fields.Int(required=True)
    results_per_page = fields.Int(required=True)
    total_results = fields.Int(required=True)


class SearchRequestSchema(CamelCaseSchema):
    """API Pagination"""
    query = fields.Str(default=None, missing=None)
    query_field = fields.Str(default="", missing="")

    @classmethod
    def get_search_values(cls, values):
        """Get search values from the query params"""
        query_params = cls().load(values)
        query_field = camel_to_snake(query_params.get("query_field"))
        query = query_params.get("query")
        if query:
            return {
                "query": query,
                "query_field": query_field,
            }

        return None
