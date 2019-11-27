import constants as const
from manage import db


def get_all_users():
    """
    This function queries the users collection in db to get all the users
    :return: dict object
    """
    return db[const.USERS_COLLECTION].find()


def get_user(key_arg):
    """
    This function queries the users collection in db to get a particular user which matches the key_arg
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        user = db[const.USERS_COLLECTION].find_one(key_arg)
        return user
    except AttributeError:
        return None


def get_colors(key_arg):
    """
    This function queries the colors collection in db to get the colors against a particular user
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        colors = db[const.COLORS_COLLECTION].find(key_arg)
        return colors
    except AttributeError:
        return None


def get_all_stages():
    """
    This function queries the stages collection in db to get all the stages
    :return: dict object
    """
    try:
        stages = db[const.STAGES_COLLECTION].find()
        return stages
    except AttributeError:
        return None


def get_service_configurations(key_arg):
    """
    This function queries the configurations collection in db to get the requested service document
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        config = db[const.CONFIGURATION_COLLECTION].find_one(key_arg)
        return config
    except AttributeError:
        return None