# -*- coding: utf-8 -*-
"""app.controller.py
This module contains shared logic for the app models.
"""
from flask import request
from flask_jwt_extended import get_jwt_identity
from marshmallow import ValidationError
from pymongo.errors import DuplicateKeyError

from app.errors import EntityNotFound


def get_logger_details(details, req, kwargs):
    """Extracts the Logger details from request or keyword args

    Args:
        details: the list of details to extract
        req: Flask request
        kwargs: controller function keyword args

    Returns:
        dict of details args with extracted values
    """
    # loading logger details
    from test.test_helper import snake_to_camel
    logger_details = {}
    # get specified arts from details, request, or keyword args
    try:
        if details:
            for detail_snake in details:
                detail_camel = snake_to_camel(detail_snake)
                # first try kwargs (assuming snake case here)
                detail_value = kwargs.get(detail_snake, None)
                if detail_value is None:
                    # next try request param values (assuming camel case here)
                    detail_value = req.values.get(detail_camel)
                    if detail_value is None and req.json is not None:
                        # last try request data (assuming camel case here)
                        detail_value = req.json.get(detail_camel)
                logger_details[detail_snake] = detail_value
    except Exception:
        pass
    # get user id from jwt
    try:
        logger_details['jwt_user_id'] = get_jwt_identity()
    except Exception:
        logger_details['jwt_user_id'] = None
    return logger_details


# exception wrapper decorator
def controller_wrapper(
        logger,
        details: list = None,
        msg: str = '',
        level: str = 'info',
):
    """Wraps Workflow Controller Requests to Centralize the Handling of Logging and Exception Handling

    Args:
        logger: the controller module logger to log with
        details: input args to tag in logs
        msg: the shared log message for controller request
        level: the logger level to log from
            info -> error

    Returns:
        The response from the Controller function or an error response
    """
    def wrapper_outer(fun):
        def wrapper_inner(*args, **kwargs):
            logger_details = get_logger_details(details, request, kwargs)
            try:
                # Start Log
                start_message = f'{msg}; Processing Request'
                if level == 'info':
                    logger.info(start_message, {**logger_details, 'response': 'started'})
                # Process Request
                response = fun(*args, **kwargs)
                # Success Log
                success_message = f'{msg}; Finished Processing Request'
                # Return Response
                try:
                    return_code = int(response[-1])
                except:
                    try:
                        return_code = response.status_code
                    except:
                        return_code = 200  # assuming 200 if we can't get
                if level == 'info':
                    logger.info(success_message, {**logger_details, 'return_code': return_code})
                return response
            # Error Logging and Responses
            except (TypeError, ValueError, ValidationError) as e:
                error_msg = f'{msg}; Input Args Error; 400 Response'
                logger.exception(error_msg, {**logger_details, 'error': str(e), 'return_code': 400})
                raise e
            except DuplicateKeyError as e:
                error_msg = f'{msg}; Duplicate Key Error; 409 Response'
                logger.exception(error_msg, {**logger_details, 'error': str(e), 'return_code': 409})
                raise e
            except EntityNotFound as e:
                error_msg = f'{msg}; Entity Not Found; 404 Response'
                logger.exception(error_msg, {**logger_details, 'error': str(e), 'return_code': 404})
                raise e
            except Exception as e:
                error_msg = f'{msg}; System Error; 500 Response'
                logger.exception(error_msg, {**logger_details, 'error': str(e), 'return_code': 500})
                raise e
        wrapper_inner.__name__ = fun.__name__
        return wrapper_inner
    return wrapper_outer
