import constants as const
from app.models import models_wrapper
from manage import microservice_db
from logger import BaseLogger

logger = BaseLogger("Login Configurations Models")


@models_wrapper(logger=logger, msg='Get All Users', throw=False)
def get_all_users():
    """
    This function queries the users collection in db to get all the users
    :return: dict object
    """
    users = microservice_db[const.USERS_COLLECTION].find()
    return users


@models_wrapper(logger=logger, msg='Get User', throw=False)
def get_user(key_arg):
    """
    This function queries the users collection in db to get a particular user which matches the key_arg
    :param key_arg: the filter criteria
    :return: dict object
    """
    user = microservice_db[const.USERS_COLLECTION].find_one(key_arg)
    return user


@models_wrapper(logger=logger, msg='Get Colors', throw=False)
def get_colors(key_arg):
    """
    This function queries the colors collection in db to get the colors against a particular user
    :param key_arg: the filter criteria
    :return: dict object
    """
    colors = microservice_db[const.COLORS_COLLECTION].find(key_arg)
    return colors


@models_wrapper(logger=logger, msg='Get All Stages', throw=False)
def get_all_stages():
    """
    This function queries the stages collection in db to get all the stages
    :return: dict object
    """
    stages = microservice_db[const.STAGES_COLLECTION].find()
    return stages


@models_wrapper(logger=logger, msg='Get Service Configurations', throw=False)
def get_service_configurations(key_arg):
    """
    This function queries the configurations collection in db to get the requested service document
    :param key_arg: the filter criteria
    :return: dict object
    """
    config = microservice_db[const.CONFIGURATION_COLLECTION].find_one(key_arg)
    return config
