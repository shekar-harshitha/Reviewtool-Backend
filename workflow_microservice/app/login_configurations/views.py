from bson.objectid import ObjectId
from flask import jsonify, make_response
from flask_api import status

import app.login_configurations.constants as const
from app.service import service_wrapper
from constants import *
from app.login_configurations.models import get_user, get_all_users, get_colors, get_all_stages, get_service_configurations
from logger import BaseLogger

logger = BaseLogger("Login Configurations View")


@service_wrapper(logger=logger, msg='Get All Users')
def get_users():
    """
    This function queries the users collection in db and forms the list of users
    :return: list of all users
    """
    user_list = get_all_users()
    users = [
        {
            const.ID: str(user[const.MONGO_ID]),
            const.LOGIN: user[const.LOGIN],
            const.NAME: user[const.NAME],
            const.STATUS: user[const.STATUS]
        }
        for user in user_list
    ]
    return users


@service_wrapper(logger=logger, msg='Get All Stages')
def get_stages():
    """
    This function queries the stages collection in db and forms the list of stages
    :return: list of all stages
    """
    stages_list = get_all_stages()
    stages = [
        {
            const.ID: str(stage[const.MONGO_ID]),
            const.STAGE: stage[const.STAGE]
        }
        for stage in stages_list
    ]
    return stages


@service_wrapper(logger=logger, msg='Get User Colors', details=['user_id'])
def get_user_colors(user_id):
    """
    This function queries the colors collection in db and forms the list of colors
    :param: user id
    :return: list of colors against a user
    """
    if not user_id or user_id == "":
        logger.error("User ID not provided.")
        return make_response(PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND)

    #colors_list = get_colors({USER_ID: ObjectId(user_id)})
    colors_list = get_colors({const.USER_ID: user_id})

    colors = [{
        const.ID: str(color[const.MONGO_ID]),
        const.TAG: color[const.TAG],
        const.COLOR: color[const.COLOR]
        } for color in colors_list
    ]
    return colors


@service_wrapper(logger=logger, msg='Get Configurations')
def get_configurations(service):
    """
    This function queries the configurations collection in db and forms the list of configurations against a service
    :param: service
    :return: list of configurations against a service
    """
    configurations = get_service_configurations({const.SERVICE: service})

    if not configurations:
        logger.info("No configurations found against service: " + service)
        return []
    return [configurations[const.CONFIGURATIONS]]


@service_wrapper(logger=logger, msg='Get Login Configurations', details=['user_id'])
def login_configurations(user_id):
    """
    This function queries the users, colors, stages, configurations collection in db
    :param: user id
    :return: colors, configurations, users, stages
    """
    from app.label.service import get_all_labels_meta_data
    if not user_id or user_id == "":
        logger.error("User ID not provided.")
        return make_response(PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND)

    user_data = get_user({const.MONGO_ID: ObjectId(user_id)})
    if not user_data:
        logger.error('Invalid User ID provided.')
        return make_response(const.USER_INVALID, status.HTTP_404_NOT_FOUND)

    users = get_users()
    # filter active user only
    users = list(filter(lambda user: user['status'] == 'Active', users))
    stages = get_stages()
    colors = get_user_colors(ObjectId(user_id))
    vr_labels = get_all_labels_meta_data()
    configs = get_configurations(const.REVIEW_TOOL_SERVICE)

    resp = {
        "vrLabels": vr_labels,
        const.USERS: users,
        const.STAGES: stages,
        const.COLORS: colors,
        const.FINAL_CONFIGURATIONS: configs
    }
    logger.info('Login user configurations returned successfully.')
    return jsonify(resp), status.HTTP_200_OK
