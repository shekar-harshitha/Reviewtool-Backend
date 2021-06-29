# -*- coding: utf-8 -*-
"""app.models.py

This module contains shared logic for the app models.

TODO: 23209 clean up exception handling
"""
from collections import Generator
from dataclasses import dataclass, asdict

import pymongo
from bson import ObjectId
from marshmallow import ValidationError
from pymongo.cursor import Cursor
from pymongo.errors import DuplicateKeyError

from app.errors import EntityNotFound

MONGO_ID = "_id"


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
                        else:  # assuming object here
                            detail_inner_value = getattr(detail_value, d_val, None)
                            logger_details[detail] = detail_inner_value
                    else:
                        detail_value = kwargs.get(detail, None)
                        logger_details[detail] = detail_value
                except:
                    logger_details[detail] = None
    except Exception:
        pass
    return logger_details


# exception wrapper decorator
def models_wrapper(
        logger,
        details: list = None,
        msg: str = '',
        level: str = 'error',
        throw: bool = True,
        return_val=None,
        exc_info=True,
):
    """Wraps Workflow Model Functions to Centralize the Handling of Logging and Exception Handling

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
        The response from the Models function or a raised exception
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


def list_to_dict(l: list) -> dict:
    """
    Transforms a list of dictionaries to a single one using attributes k and v
    ex:
        list ->     k: temp     v: 42
                    K: area     v: 124
        dict ->     temp: 42    area: 124
    Args:
        l: list of dict containing attributes k(keys) and v(values)
    Returns:
        dict mapped from list of dictionary key values
    """
    d = {}
    for li in l:
        d[li['k']] = li['v']
    return d


def apply_search_to_query(
        search: dict,
        db_filter: dict
) -> dict:
    """Apply search query to DB query

    Args:
        search: the search query details
        db_filter: filter to apply to DB

    Returns:
        dict: updated db_filter with query
    """
    collection_field = search["query_field"]
    # case insensitive contains search
    db_filter[collection_field] = {
        '$regex': search["query"], '$options': 'i'
    }
    return db_filter


def apply_status_filter_to_query(
        status_filter: list,
        db_filter: dict
) -> dict:
    """Apply status filter to DB query

    Args:
        status_filter: the status filter details
        db_filter: filter to apply to DB

    Returns:
        dict: updated db_filter with query
    """
    db_filter["state_id"] = {
        "$in": [ObjectId(_id) for _id in status_filter]
    }
    return db_filter


def apply_pagination_to_query_cursor(
        pagination_request: dict,
        query_cursor: Cursor,
):
    """Apply status filter to DB query

    Args:
        pagination_request: the pagination_request details
        query_cursor: query_cursor from DB query

    Returns:
        dict: updated db_filter with query
    """
    # get initial count
    initial_count = query_cursor.count()
    # get
    order_by = pagination_request["order_by"]
    order = pymongo.ASCENDING if pagination_request["order"] == 'asc' else pymongo.DESCENDING
    limit = pagination_request["off_set"]
    page_number = pagination_request["page"]
    skip = (page_number - 1) * limit if page_number > 0 else 0
    # order by
    if order_by:
        query_cursor = query_cursor.sort(order_by, order)
    # paginate
    query_cursor = query_cursor.skip(skip).limit(limit)
    # returns
    pagination_response = {
        "page": page_number,
        "results_per_page": limit,
        "total_results": initial_count,
    }
    return query_cursor, pagination_response


@dataclass
class DAOAbstract:
    """Abstract for a DAO dataclass"""

    def as_dao_dic(self):
        """Generate a dict with _id removed if its set to -1 to store into the database"""
        model = asdict(self)
        if str(model[MONGO_ID]) == "-1" or model[MONGO_ID] is None:
            del model[MONGO_ID]
        return model
