# -*- coding: utf-8 -*-
"""app.service.py

This module contains shared service logic for the app models.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass
from marshmallow import ValidationError
from pymongo.errors import DuplicateKeyError

from app.errors import EntityNotFound


@dataclass
class LabelLocation:
    """Encounter Label Location Object"""
    page_id: str
    start_idx: int
    end_idx: int


def get_logger_details(details, kwargs):
    """Extracts the Logger details from request or keyword args

    Args:
        details: the list of details to extract
        kwargs: controller function keyword args

    Returns:
        dict of details args with extracted values
    """
    # loading logger details
    logger_details = {}
    # get specified arts from details, request, or keyword args
    try:
        if details:
            for detail in details:
                try:
                    if '.' in detail:
                        d_obj, d_val = detail.split('.', 1)
                        detail_value = kwargs.get(d_obj, {})
                        if type(detail_value) == dict:
                            detail_inner_value = detail_value.get(d_val, None)
                            logger_details[detail] = detail_inner_value
                        else:
                            detail_inner_value = getattr(detail_value, d_val, None)
                            logger_details[detail] = detail_inner_value
                    else:
                        detail_value = kwargs.get(detail, None)
                        logger_details[detail] = detail_value
                except:
                    logger_details[detail] = None
    except:
        pass
    return logger_details


# exception wrapper decorator
def service_wrapper(
        logger,
        details: list = None,
        msg: str = '',
        level: str = 'error',
        throw: bool = True,
        return_val=None,
        exc_info=True,
):
    """Wraps Workflow Service Functions to Centralize the Handling of Logging and Exception Handling

    Args:
        logger: the controller module logger to log with
        details: input args to tag in logs
        msg: the shared log message for controller request
        level: the logger level to log from
            info -> error
        throw: whether to raise exception when exception occurs
        return_val: the return value to use when exception occurs but we are not raising exception
        exc_info: to print exception information (default: False)

    Returns:
        The response from the Service function or a raised exception
    """
    def wrapper_outer(fun):
        def wrapper_inner(*args, **kwargs):
            logger_details = get_logger_details(details, kwargs)
            try:
                # Start Log
                start_message = f'{msg}; Processing Request'
                if level == 'info':
                    logger.info(start_message, {**logger_details, 'response': 'started'})
                # Process Request
                response = fun(*args, **kwargs)
                # Success Log
                success_message = f'{msg}; Finished Processing Request'
                if level == 'info':
                    logger.info(success_message, {**logger_details})
                return response
            # Error Logging and Responses
            except (TypeError, ValueError, ValidationError) as e:
                error_msg = f'{msg}; Input Args Error'
                logger.exception(error_msg, {**logger_details, 'error': str(e)}, exc_info=exc_info)
                if throw:
                    raise e
                else:
                    return return_val
            except DuplicateKeyError as e:
                error_msg = f'{msg}; Duplicate Key Error'
                logger.exception(error_msg, {**logger_details, 'error': str(e)}, exc_info=exc_info)
                if throw:
                    raise e
                else:
                    return return_val
            except EntityNotFound as e:
                error_msg = f'{msg}; Entity Not Found'
                logger.exception(error_msg, {**logger_details, 'error': str(e)}, exc_info=exc_info)
                if throw:
                    raise e
                else:
                    return return_val
            except Exception as e:
                error_msg = f'{msg}; System Error'
                logger.exception(error_msg, {**logger_details, 'error': str(e)}, exc_info=exc_info)
                if throw:
                    raise e
                else:
                    return return_val
        wrapper_inner.__name__ = fun.__name__
        return wrapper_inner
    return wrapper_outer
