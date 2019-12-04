from string import Template

import jwt
from datetime import timedelta, datetime

from flask import jsonify, Request
from flask_api import status
from flask_jwt_extended import create_access_token
from flask_mail import Message
from app.logger import AuthenticationLogger as logger
import app.authentication.constants as const
from app.authentication.models import get_user
from app.constants import *
from app.manage import app, mail
from app.manage import bcrypt


def login_view(request: Request) -> (str, int):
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


def get_message_body(username: str) -> Template:
    """
    :param username:
    Compiles the body of the email with the reset link for the user ∂∂and returns that email body.
    :return:
    """
    token = jwt.encode(
        {
            "username": username,
            "expiry_time": (datetime.now() + timedelta(minutes=10)).strftime(
                "%m-%d-%Y %HH:%MM"
            ),
        },
        "reset_password_secret",
    ).decode("utf-8")
    reset_password_link = f"{app.config.get('RESET_PASSWORD_LINK')}?token={token}"
    return const.PASSWORD_RESET_TEMPLATE.substitute(
        name=username.title(), password_link=reset_password_link
    )


def send_email(username: str, user_email: str) -> None:
    """
    :param username:
    :param user_email:
    This function will take the email of user and send an email on that email address
    containing the link to reset the password.
    :return:
    """
    msg = Message(
        const.FORGOT_PASSWORD,
        sender=app.config.get("MAIL_SENDER"),
        recipients=[user_email],
    )
    msg.html = get_message_body(username)
    mail.send(msg)


def forgot_password_view(request: Request) -> (str, int):
    """
    :param request:
        This function will take username from the user and then check if the user is valid.
        If user is valid, then get his email and send him reset_password link on that email
        which will have expiry time.
    :return:
    """
    username = request.form.get("username")
    if not username:
        logger.error("No username provided. Please provide a valid username.")
        return jsonify(NOT_VERIFIED), status.HTTP_400_BAD_REQUEST

    user = get_user({const.LOGIN: username})
    if not user:
        logger.error(
            "No User found against the provided username. Please verify the credentials again!"
        )
        return jsonify(NOT_VERIFIED), status.HTTP_400_BAD_REQUEST

    send_email(username, user["email"])
    return jsonify(EMAIL_SENT_RESPONSE), status.HTTP_200_OK
