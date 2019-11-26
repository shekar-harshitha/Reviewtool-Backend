from datetime import datetime, timedelta

import jwt
from bson.objectid import ObjectId
from flask import jsonify, make_response
from flask_api import status
from manage import bcrypt

import constants as const
from constants import *
from manage import app
from login_configurations.models import get_user, get_all_users, get_colors, get_all_stages
#from configurations.views import get_configurations


def get_users():
    user_list = get_all_users()
    users = [
        {
            const.ID: str(user[MONGO_ID]),
            LOGIN: user[LOGIN],
            NAME: user[NAME]
        }
        for user in user_list
    ]
    return users


def get_stages():
    stages_list = get_all_stages()

    stages = []
    for stage in stages_list:
        stages.append(stage[STAGE])
    return stages


def get_user_colors(user_id):
    if not user_id or user_id == "":
        return make_response(PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND)

    #colors_list = get_colors({USER_ID: ObjectId(user_id)})
    colors_list = get_colors({USER_ID: user_id})

    colors = [{
        TAG: color[TAG],
        COLOR: color[COLOR]
        } for color in colors_list
    ]
    return colors


def login_configurations(user_id):
    if not user_id or user_id == "":
        return make_response(PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND)

    user_data = get_user({MONGO_ID: ObjectId(user_id)})
    if not user_data:
        return make_response(PARAM_INVALID, status.HTTP_404_NOT_FOUND)

    users = get_users()
    stages = get_stages()
    colors = get_user_colors(user_id)
    configs = []

    resp = {USERS: users, STAGES: stages, COLORS: colors, CONFIGURATIONS: configs}
    return jsonify(resp), status.HTTP_200_OK


