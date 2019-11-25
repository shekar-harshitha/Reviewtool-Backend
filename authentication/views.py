from datetime import datetime, timedelta

import jwt
from bson.objectid import ObjectId
from flask import jsonify
from flask_api import status
from manage import bcrypt

import constants as const
from constants import *
from manage import app
from authentication.models import get_user, get_all_users


def get_users_helper():
    user_list = get_all_users()
    resp = dict()
    resp['users'] = [
        {
            const.ID: str(user[MONGO_ID]),
            LOGIN: user[LOGIN],
            NAME: user[NAME]
        }
        for user in user_list
    ]
    return jsonify(resp), status.HTTP_200_OK


def get_token(user_id, creation_time, expiry_time):
    return jwt.encode(
        {
            CREATION_TIME: creation_time.strftime("%m-%d-%Y %HH:%MM"),
            MONGO_ID: str(user_id),
            EXPIRY_TIME: expiry_time.strftime("%m-%d-%Y %HH:%MM")
        },
        app.config.get(const.SECRET_KEY)
    ).decode(UTF_8)


def login_helper(request):
    auth = request.authorization
    if not auth or not auth.username or not auth.password:
        return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED

    user = get_user({LOGIN: auth.username})
    if not user:
        return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED
    if bcrypt.check_password_hash(user[const.PASSWORD], auth.password):
        token = get_token(
            user[MONGO_ID], creation_time=datetime.utcnow(), expiry_time=(datetime.utcnow() + timedelta(days=365))
        )
        return jsonify({TOKEN: token}), status.HTTP_200_OK

    return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED


def logout_helper(request):
    user_object_id = request.json[const.USER_ID]
    if not user_object_id:
        return jsonify(PARAM_UNAVAILABLE), status.HTTP_401_UNAUTHORIZED

    query_args = {MONGO_ID: ObjectId(user_object_id)}
    user_entry = get_user(query_args)
    if not user_entry:
        return jsonify(PARAM_UNAVAILABLE), status.HTTP_401_UNAUTHORIZED

    return jsonify(LOGOUT_MSG), status.HTTP_200_OK


