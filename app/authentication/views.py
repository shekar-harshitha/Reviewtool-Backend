from datetime import timedelta

from flask import jsonify, Request
from flask_api import status
from flask_jwt_extended import create_access_token
from app.logger import AuthenticationLogger as logger
import app.authentication.constants as const
from app.authentication.models import get_user
from app.constants import *
from app.manage import app
from app.manage import bcrypt


def login_helper(request: Request) -> (str, int):
    """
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
        logger.info("Username or password not found in request.")
        return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED

    user = get_user({const.LOGIN: auth.username})
    if not user:
        logger.error(
            "No User found against the provided username. Please verify the credentials again!"
        )
        return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED

    if bcrypt.check_password_hash(user[const.PASSWORD], auth.password):
        token = create_access_token(
            identity=str(user[const.MONGO_ID]),
            expires_delta=timedelta(minutes=app.config[const.TOKEN_EXPIRE_DELTA]),
        )
        logger.info(
            "Token has been created successfully against the user. Returning the response now"
        )
        return (
            jsonify(
                {
                    const.TOKEN: token,
                    const.NAME: user[const.NAME],
                    const.USER_ID: str(user[const.MONGO_ID]),
                    const.EMAIL: user[const.EMAIL],
                    const.LOGIN: user[const.LOGIN],
                    const.TOKEN_EXPIRY_MINUTES: app.config[const.TOKEN_EXPIRE_DELTA]
                    * 60,
                }
            ),
            status.HTTP_200_OK,
        )

    logger.error(
        f"Passwords do not match for {auth.username}. Please check the password and try again!"
    )
    return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED
