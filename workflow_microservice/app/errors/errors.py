# -*- coding: utf-8 -*-
"""Flask Application error handlers."""
from flask import Blueprint, Response, make_response
from marshmallow import ValidationError
from pymongo.errors import DuplicateKeyError

from app.errors import EntityNotFound

errors = Blueprint('errors', __name__)


def get_error_response(error, message, status_code, success, error_type=None):
    if error_type is None:
        error_type = error.__class__.__name__
    response = {
        'success': success,
        'error': {
            'type': error_type,
            'message': message
        }
    }
    return make_response(response, status_code)


@errors.app_errorhandler(ValidationError)
def handle_error(error) -> Response:
    message = [str(x) for x in error.args]
    status_code = 400
    success = False
    return get_error_response(error, message, status_code, success)


@errors.app_errorhandler(EntityNotFound)
def handle_entity_not_found(error) -> Response:
    message = error.msg
    status_code = 404
    success = False
    return get_error_response(error, message, status_code, success)


@errors.app_errorhandler(TypeError)
def handle_type_error(error) -> Response:
    message = error.msg
    status_code = 400
    success = False
    return get_error_response(error, message, status_code, success)


@errors.app_errorhandler(ValueError)
def handle_type_error(error) -> Response:
    message = error.msg
    status_code = 400
    success = False
    return get_error_response(error, message, status_code, success)


@errors.app_errorhandler(DuplicateKeyError)
def handle_duplicate_key_error(error) -> Response:
    message = error.msg
    status_code = 409
    success = False
    return get_error_response(error, message, status_code, success)


@errors.app_errorhandler(Exception)
def handle_unexpected_error(error) -> Response:
    message = 'An unexpected error has occurred.'
    status_code = 500
    success = False
    return get_error_response(error, message, status_code, success, 'UnexpectedException')
