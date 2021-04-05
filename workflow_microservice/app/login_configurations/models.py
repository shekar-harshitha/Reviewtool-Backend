import constants as const
from manage import microservice_db
from logger import LoginConfigurationsLogger as logger


def get_all_users():
    """
    This function queries the users collection in db to get all the users
    :return: dict object
    """
    try:
        users = microservice_db[const.USERS_COLLECTION].find()
        return users
    except Exception:
        logger.exception("Exception occurred while getting users.")
        return None


def get_user(key_arg):
    """
    This function queries the users collection in db to get a particular user which matches the key_arg
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        user = microservice_db[const.USERS_COLLECTION].find_one(key_arg)
        return user
    except AttributeError:
        logger.error("Invalid attribute: " + key_arg)
        return None


def get_colors(key_arg):
    """
    This function queries the colors collection in db to get the colors against a particular user
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        colors = microservice_db[const.COLORS_COLLECTION].find(key_arg)
        return colors
    except AttributeError:
        logger.error("Invalid attribute: " + key_arg)
        return None


def get_all_stages():
    """
    This function queries the stages collection in db to get all the stages
    :return: dict object
    """
    try:
        stages = microservice_db[const.STAGES_COLLECTION].find()
        return stages
    except Exception:
        logger.exception("Exception occurred while getting stages.")
        return None


def get_service_configurations(key_arg):
    """
    This function queries the configurations collection in db to get the requested service document
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        config = microservice_db[const.CONFIGURATION_COLLECTION].find_one(key_arg)
        return config
    except AttributeError:
        logger.error("Invalid attribute: " + key_arg)
        return None
