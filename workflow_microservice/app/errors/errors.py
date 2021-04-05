# -*- coding: utf-8 -*-
"""Flask Application error handlers."""
from flask import Blueprint, Response, make_response, current_app
from marshmallow import ValidationError

from app.errors import EntityNotFound

errors = Blueprint('errors', __name__)


@errors.app_errorhandler(ValidationError)
def handle_error(error) -> Response:
    current_app.logger.exception(error)
    message = [str(x) for x in error.args]
    status_code = 400
    success = False
    response = {
        'success': success,
        'error': {
            'type': error.__class__.__name__,
            'message': message
        }
    }

    return make_response(response, status_code)


@errors.app_errorhandler(EntityNotFound)
def handle_entity_not_found(error) -> Response:
    current_app.logger.exception(error)
    message = error.msg
    status_code = 404
    success = False
    response = {
        'success': success,
        'error': {
            'type': error.__class__.__name__,
            'message': message
        }
    }

    return make_response(response, status_code)


@errors.app_errorhandler(Exception)
def handle_unexpected_error(error) -> Response:
    current_app.logger.exception(error)
    status_code = 500
    success = False
    response = {
        'success': success,
        'error': {
            'type': 'UnexpectedException',
            'message': 'An unexpected error has occurred.'
        }
    }

    return make_response(response, status_code)
