# -*- coding: utf-8 -*-
"""v2.models.py

This module contains shared logic for the v2 models.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass, asdict

MONGO_ID = "_id"


@dataclass
class DAOAbstract:
    """Abstract for a DAO dataclass"""

    def as_dao_dic(self):
        """Generate a dict with _id removed if its set to -1 to store into the database"""
        encounter = asdict(self)
        if encounter[MONGO_ID] == -1 or encounter[MONGO_ID] == "-1":
            del encounter[MONGO_ID]
        return encounter
