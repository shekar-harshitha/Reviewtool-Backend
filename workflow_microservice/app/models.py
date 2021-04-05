# -*- coding: utf-8 -*-
"""app.models.py

This module contains shared logic for the app models.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, asdict

from bson import ObjectId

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


@dataclass
class DAOAbstract:
    """Abstract for a DAO dataclass"""

    def as_dao_dic(self):
        """Generate a dict with _id removed if its set to -1 to store into the database"""
        model = asdict(self)
        if str(model[MONGO_ID]) == "-1" or model[MONGO_ID] is None:
            del model[MONGO_ID]
        return model
