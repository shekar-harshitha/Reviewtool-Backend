from typing import Dict

from pymongo.cursor import Cursor

import constants as const
from manage import db


def get_all_users() -> Cursor:
    """
        Returns all users from users collection.
    """
    return db[const.USERS_COLLECTION].find()


def get_user(key_arg) -> (Dict[str, str] or None):
    """
    :param key_arg:
    Takes an input key value pair and search the users database against that kay value pair and returns the record.
    :return:
    """
    try:
        user = db[const.USERS_COLLECTION].find_one(key_arg)
        return user
    except AttributeError:
        return None
