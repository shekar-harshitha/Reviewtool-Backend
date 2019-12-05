from typing import Dict
from app.logger import AuthenticationLogger as logger
import app.authentication.constants as const
import app.constants as constants
from app.manage import microservice_db


def get_user(key_arg) -> (Dict[str, str] or None):
    """
    :param key_arg:
    Takes an input key value pair and search the users database against that kay value pair and returns the record.
    :return:
    """
    try:
        user = microservice_db[constants.USERS_COLLECTION].find_one(key_arg)
        return user
    except Exception:
        logger.exception(
            f"Exception occurred while getting user against username {key_arg[const.LOGIN]}"
        )
        return None
