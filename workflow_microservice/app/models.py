# -*- coding: utf-8 -*-
"""app.models.py

This module contains shared logic for the app models.

TODO: 23209 clean up exception handling
"""
from collections import Generator
from dataclasses import dataclass, asdict

import pymongo
from bson import ObjectId
from pymongo.cursor import Cursor

MONGO_ID = "_id"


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
