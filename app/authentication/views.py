from datetime import timedelta, datetime
from string import Template
from typing import Dict
from pymongo import errors
import jwt
from flask import jsonify, Request, redirect, make_response
from flask_api import status
from flask_mail import Message
import authentication.constants as const
from authentication.models import (
    login_user,
    create_dict,
    response_user,
    get_user,
    update_user_password_email,
    update_user_password_id,
    get_users,
    add_user,
    update_user,
    change_status_user
)
from constants import *
from logger import AuthenticationLogger as logger
from manage import app, mail, bcrypt
from bson.objectid import ObjectId
from flask_jwt_extended import create_access_token


def login_response(request: Request) -> (str, int):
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
    if not auth or not auth.password or not auth.username:
        logger.info("Username or password not found in request.")
        return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED
    user = login_user(auth.username, auth.password)
    if not user:
        logger.info("Username or password not found in request.")
        return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED
    else:
        token = create_access_token(
            identity=str(user[const.MONGO_ID]),
            user_claims=create_dict(user, [const.USER_TYPE, const.USER_ROLE]),
            expires_delta=timedelta(minutes=app.config[const.TOKEN_EXPIRE_DELTA]),
        )
        user = jsonify(
                {**response_user(user),
                 **{
                     const.TOKEN: token,
                     const.USER_ID: str(user[const.MONGO_ID]),
                     const.TOKEN_EXPIRY_MINUTES: app.config[const.TOKEN_EXPIRE_DELTA] * 60,
                 }})
        
        return user, status.HTTP_200_OK


def get_message_body(username: str, user_email: str, password: str) -> Template:
    """
    :param username:
    :param user_email:
    Compiles the body of the email with the reset link for the user ∂∂and returns that email body.
    :return:
    """
    token = jwt.encode(
        {
            const.EMAIL: user_email,
            const.EXPIRY_TIME: (datetime.now() + timedelta(minutes=10)).strftime(
                const.DATETIME_FORMAT
            ),
        },
        app.config.get(const.RESET_PASSWORD_KEY),
    ).decode(const.UTF_8)
    return const.PASSWORD_RESET_TEMPLATE.substitute(
        name=username.title(), password=password, homePageURL= const.HOME_PAGE_URL
    )


def send_email(username: str, user_email: str, password: str) -> None:
    """
    :param username:
    :param user_email:
    This function will take the email of user and send an email on that email address
    containing the link to reset the password.
    :return:
    """
    msg = Message(
        const.RESET_PASSWORD,
        sender=app.config.get(const.MAIL_SENDER),
        recipients=[user_email],
    )
    msg.html = get_message_body(username, user_email, password)
    msg.msgId = msg.msgId.split(const.MSG_ID_SEPARATOR)[0] + const.SYSTEM_NAME
    mail.send(msg)


def forgot_password_response(request: Request) -> (str, int):
    """
    :param request:
        This function will take username from the user and then check if the user is valid.
        If user is not deleted, then get his email and send him a temporary password on that email
        which will have expiry time.
    :return:
    """
    user_email = request.json.get(const.EMAIL)
    user = get_user({const.EMAIL: user_email})
    if not user:
        logger.error(
            "No User found against the provided email. Please verify the credentials again!"
        )
        return const.INVALID_USER_RESPONSE
    
    
    if user.get(const.STATUS) == const.DELETED:
        logger.error(
            "User deleted, please contact admin for reactivation"
        )
        return make_response({const.MESSAGE: "User deleted, please contact admin for reactivation"}, status.HTTP_404_NOT_FOUND)

    password = request.json.get(const.PASSWORD)
    update_user_password_email(user_email, password)
    change_status_user({const.EMAIL: user_email}, const.INACTIVE)

    send_email(user[const.USERNAME], user_email, password)
    return const.EMAIL_SUCCESS_RESPONSE


def reset_password_view(request: Request) -> (str, Dict[str, str or bool]):
    """
    :param request:
    This function gets the token for the request and then decode that token and extract the username and expiry time
    from the token. Then it checks if the expiry time is not less than the current time. If not we return the
    reset password template along with True response.
    If at any point the token seems to appear invalid, we return the False response indicating that link might have
    expired or is invalid.
    :return:
    """
    if not request.values.get(const.TOKEN):
        data = const.EXPIRED_LINK_RESPONSE
    else:
        try:
            data = jwt.decode(
                request.values[const.TOKEN], app.config.get(const.RESET_PASSWORD_KEY)
            )
        except:
            return const.RESET_PASSWORD_HTML, const.EXPIRED_LINK_RESPONSE

        if const.EMAIL and const.EXPIRY_TIME not in data.keys():
            data = const.EXPIRED_LINK_RESPONSE
        else:
            email, expiry_time = data[const.EMAIL], data[const.EXPIRY_TIME]
            expiry_time = datetime.strptime(expiry_time, const.DATETIME_FORMAT)
            data = dict(response=True, email=email)
            if datetime.now() > expiry_time:
                data = const.EXPIRED_LINK_RESPONSE

    return const.RESET_PASSWORD_HTML, data


def reset_password_response(request):
    """
    :param request:
    This view just takes the email and password and reset the password against the email provided and then redirects
    to the homepage_url
    :return:
    """
    user_email = request.form.get(const.EMAIL)
    password = request.form.get(const.PASSWORD)
    update_user_password_email(user_email, password)
    return redirect(app.config.get(const.HOMEPAGE_URL))


def change_password_response(identity, request):
    try:
        password = request.json.get(const.PASSWORD)
        update_user_password_id(ObjectId(identity), password)
        return make_response(const.PASSWORD_CHANGED), status.HTTP_202_ACCEPTED
    except Exception as e:
        return make_response({ERROR: str(e)}), status.HTTP_404_NOT_FOUND


def get_users_response():
    try:
        users = [response_user(user) for user in get_users()]
        return jsonify(dict(users=users)), status.HTTP_200_OK
    except Exception as e:
        return make_response(({ERROR: str(e)}), status.HTTP_400_BAD_REQUEST)


def get_user_response(user_id):
    """
        Get user data against customer object Id
    """
    try:
        user_id = ObjectId(user_id)
        user = get_user({const.MONGO_ID: user_id})
        return jsonify(response_user(user)), status.HTTP_200_OK
    except TypeError:
        return make_response({ERROR: const.USER_ID_NOT_FOUND}, status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return make_response(({ERROR: str(e)}), status.HTTP_400_BAD_REQUEST)


def add_user_response(request: Request):
    """

    """
    required = [const.USER_ROLE, const.USER_TYPE, const.EMAIL, const.PASSWORD, const.USERNAME]
    user_raw = request.json
    if not all([user_raw.get(k) for k in required]):
        return make_response({ERROR: const.NO_REQUIRED_FIELD}, status.HTTP_400_BAD_REQUEST)
    try:
        new_user = add_user(user_raw)

        if new_user:
            send_email(new_user[const.USERNAME], new_user[const.EMAIL], new_user[const.PASSWORD])
            return make_response(
                {
                    MESSAGE: str(new_user[const.EMAIL]) + const.CREATED,
                    const.USER_ID: str(new_user["_id"])
                }, status.HTTP_200_OK)
        return make_response({ERROR: const.ACCOUNT_EXIST}, status.HTTP_409_CONFLICT)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_400_BAD_REQUEST)



def delete_user_response(user_id):
    """

    """
    try:
        deleted = change_status_user({const.MONGO_ID: ObjectId(user_id)}, const.DELETED)
        return make_response({MESSAGE: str(user_id)}, status.HTTP_200_OK)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_400_BAD_REQUEST)


def update_user_response(user_id, request: Request):
    try:
        matched = update_user(user_id, request.json)
        return make_response({MESSAGE: MONGO_UPDATED}, status.HTTP_200_OK)
    except ValueError as e:
        return make_response({ERROR: str(e)}, status.HTTP_404_NOT_FOUND)
    except errors.DuplicateKeyError as e:
        return make_response({ERROR: const.DUPLICATE_ERROR}, status.HTTP_409_CONFLICT)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_400_BAD_REQUEST)
