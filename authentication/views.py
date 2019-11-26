from datetime import timedelta

from flask import jsonify, Request
from flask_api import status
from flask_jwt_extended import create_access_token

import constants as const
from authentication.models import get_user, get_all_users
from constants import *
from manage import app
from manage import bcrypt


def get_users_helper() -> (str, int):
    """
    This function returns all the Users present in database.

    :return json_response, status:
    """
    user_list = get_all_users()
    resp = dict()
    resp["users"] = [
        {const.ID: str(user[MONGO_ID]), LOGIN: user[LOGIN], NAME: user[NAME]}
        for user in user_list
    ]
    return jsonify(resp), status.HTTP_200_OK


def login_helper(request: Request) -> (str, int):
    """
    :type request: object
    :param request:

    We are using Basic Auth to validate the user login. This function takes the request object and get
    the username and password from request.authorization object. Then it verifies the user object and
    checks the password against the password hash of that user.
    If the password hashes matches with the password provided, it will return a response containing token
    Else a user friendly error message will be returned that can help user to identify the mistake he is doing.

    :return json_response, status:
    """
    auth = request.authorization
    if not auth or not auth.username or not auth.password:
        return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED

    user = get_user({LOGIN: auth.username})
    if not user:
        return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED
    if bcrypt.check_password_hash(user[const.PASSWORD], auth.password):

        token = create_access_token(
            identity=str(user[MONGO_ID]),
            expires_delta=timedelta(minutes=app.config[const.TOKEN_EXPIRE_DELTA]),
        )
        return jsonify({TOKEN: token}), status.HTTP_200_OK

    return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED
