# -*- coding: utf-8 -*-
"""v2.models.py

This module contains shared logic for the v2 models.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, asdict

from bson import ObjectId

MONGO_ID = "_id"


@dataclass
class DAOAbstract:
    """Abstract for a DAO dataclass"""

    def as_dao_dic(self):
        """Generate a dict with _id removed if its set to -1 to store into the database"""
        model = asdict(self)
        if str(model[MONGO_ID]) == "-1" or model[MONGO_ID] is None:
            del model[MONGO_ID]
        return model
