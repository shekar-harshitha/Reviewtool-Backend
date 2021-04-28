from datetime import timedelta, datetime
from string import Template, ascii_letters, digits
from secrets import choice
from typing import Dict
from pymongo import errors
import jwt
from flask import jsonify, Request, redirect, make_response
from flask_api import status
from flask_mail import Message
import app.authentication.constants as const
from app.authentication.models import (
    login_user,
    create_dict,
    response_user,
    get_user,
    update_user_password_email,
    update_user_password_id,
    get_users,
    add_user,
    update_user,
    change_status_user,
    get_user_v2
)
from constants import *
from logger import AuthenticationLogger as logger
from manage import app, mail
from bson.objectid import ObjectId
from flask_jwt_extended import create_access_token, jwt_required, jwt_refresh_token_required, get_jwt_identity, \
    create_refresh_token


def login_response(request: Request) -> (str, int):
    """
    :param request:

    We are using Basic Auth to validate the user login. This function takes the request object and
    get the username and password from request.authorization object. Then it verifies the user
    object and checks the password against the password hash of that user.
    If the password hashes matches with the password provided, it will return a response containing
    token
    Else a user friendly error message will be returned that can help user to identify the mistake
    he is doing.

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
        refresh_token = create_refresh_token(
            identity=str(user[const.MONGO_ID]),
            user_claims=create_dict(user, [const.USER_TYPE, const.USER_ROLE]),
            expires_delta=timedelta(minutes=app.config[const.REFRESH_TOKEN_EXPIRE_DELTA]),
        )
        user = jsonify(
                {**response_user(user),
                 **{
                     const.TOKEN: token,
                     const.REFRESH_TOKEN: refresh_token,
                     const.USER_ID: str(user[const.MONGO_ID]),
                     const.TOKEN_EXPIRY_MINUTES: app.config[const.TOKEN_EXPIRE_DELTA],
                 }})
        
        return user, status.HTTP_200_OK


def refresh_user_token() -> (str, int):
    user_id = get_jwt_identity()
    user = get_user_v2(user_id)
    token = create_access_token(
        identity=str(user[const.MONGO_ID]),
        user_claims=create_dict(user, [const.USER_TYPE, const.USER_ROLE]),
        expires_delta=timedelta(minutes=app.config[const.TOKEN_EXPIRE_DELTA]),
    )
    response = jsonify({
        const.TOKEN: token,
        const.USER_ID: str(user[const.MONGO_ID]),
        const.TOKEN_EXPIRY_MINUTES: app.config[const.TOKEN_EXPIRE_DELTA],
     })
    return response, status.HTTP_200_OK


def get_message_body(username: str, user_email: str, password: str) -> Template:
    """
    Compiles the body of the email with the reset link for the user ∂∂and returns that email body.
    Args:
        username: Username
        user_email: Email
        password: Password

    Returns:
        HTML Template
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
        name=username.title(), password=password, homePageURL=const.HOME_PAGE_URL
    )


def send_email(username: str, user_email: str, password: str) -> None:
    """
    Generate and send reset password email,
    Send email message with updated password to users email.
    Args:
        username: string
        user_email: string
        password: string

    Returns: None

    """
    msg = Message(
        const.RESET_PASSWORD,
        sender=app.config.get(const.MAIL_SENDER),
        recipients=[user_email],
    )
    msg.html = get_message_body(username, user_email, password)
    msg.msgId = msg.msgId.split(const.MSG_ID_SEPARATOR)[0] + const.SYSTEM_NAME
    mail.send(msg)


def is_valid(password: str, special_char: str):
    if len(password) < 8:
        return False
    if not any(c in password for c in special_char):
        return False
    if not any(c.isdigit() for c in password):
        return False
    if not any(c.islower() for c in password):
        return False
    if not any(c.isupper() for c in password):
        return False
    return True


def generate_secure_password(password_length: int) -> (str):
    """
    Generate secure password
    Args:
        password_length: int
    
    Returns: 
        string
    """
    alphabet = ascii_letters + digits  + const.SPECIAL_CHAR
    password = ''
    while not is_valid(password, const.SPECIAL_CHAR):
        password = "".join(choice(alphabet) for i in range(password_length))
    return password


def forgot_password_response(request: Request) -> (str, int):
    """
    Get user email and password from Request object. Validates get user by email and update password
    field.
    If user is not found Invalid user response, 404
    If user is deleted, contact admin for reactivation message, 403
    which will have expiry time.
    Args:
        request: {
            "email": "string"
        }

    Returns:
        "200", {"message": "Email has been sent to your provided email address. Please check your
        email now."}
        or
        "403", {message: User deleted, please contact admin for reactivation}
        or
        "404", {"message": "Email does not exist. Please try again!"}
    """
    user_email = request.json.get(const.EMAIL)
    user = get_user({const.EMAIL: user_email})
    if not user:
        logger.error(
            "No User found against the provided email. Please verify the credentials again!"
        )
        return make_response(const.INVALID_USER_RESPONSE, status.HTTP_404_NOT_FOUND)
    
    if user.get(const.STATUS) == const.DELETED:
        logger.error(
            "User deleted, please contact admin for reactivation"
        )
        return make_response(
            {const.MESSAGE: "User deleted, please contact admin for reactivation"},
            status.HTTP_403_FORBIDDEN
        )

    password = generate_secure_password(const.PASSWORD_LENGTH)
    update_user_password_email(user_email, password)
    change_status_user({const.EMAIL: user_email}, const.INACTIVE)

    send_email(user[const.USERNAME], user_email, password)
    return make_response(const.EMAIL_SUCCESS_RESPONSE, status.HTTP_200_OK)


def reset_password_view(request: Request) -> (str, Dict[str, str or bool]):
    """
    DEPRECATED
    Decode and validate JWT, and extract the user's email.

    Args:
        "request": {
            "values": {
                "token": String
            }
        }
    Returns: tuple(URL, {response=bool, email=string})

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


def reset_password_response(request: Request):
    """
    Get email and password from Request object, update user password field by matching the email
    from the request. Redirect to the homepage_url.

    Args:
        request: {
            "email": {
                "type":String,
                "format": "email",
                "required": true
            }
            "password": {
                "type": String,
                "required": true
            }
        }

    Returns: 302, {redirect to home page}

    """
    user_email = request.form.get(const.EMAIL)
    password = request.form.get(const.PASSWORD)
    update_user_password_email(user_email, password)
    return redirect(app.config.get(const.HOMEPAGE_URL))


def change_password_response(_id: str, request: Request):
    """
    Update users password based on <_id> lookup as database _id.

    Get password from Request object, then update user and return a response 202
    Args:
        _id: String
        request: {
            "password": {
                "type": String,
                "required": true
            }
        }

    Returns:
        202, {"message":"Password Changed"}
        Or
        404, {"error": "python error"}
    """
    try:
        password = request.json.get(const.PASSWORD)
        update_user_password_id(ObjectId(_id), password)
        return make_response(const.PASSWORD_CHANGED, status.HTTP_202_ACCEPTED)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_404_NOT_FOUND)


def get_users_response():
    """
    Get all Users in the user collection as User Objects.
    Returns:
        "200", {"users":[User]}
        "400", {"error":"python error"}
    """
    try:
        users = [response_user(user) for user in get_users()]
        return make_response(dict(users=users), status.HTTP_200_OK)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_400_BAD_REQUEST)


def get_user_response(user_id):
    """
    Get User from users collection,
    Args:
        user_id: string

    Returns:
        200, User
        or
        404, User ID is not found
        or
        400, python error
    """
    try:
        user_id = ObjectId(user_id)
        user = get_user({const.MONGO_ID: user_id})
        return make_response(response_user(user), status.HTTP_200_OK)
    except TypeError:
        return make_response({ERROR: const.USER_ID_NOT_FOUND}, status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return make_response(({ERROR: str(e)}), status.HTTP_400_BAD_REQUEST)


def add_user_response(request: Request):
    """
    Validate request keys and Add user to the user collection.
    Send an email to the new user.

    Args:
        request: {
            "full_name": {
                "type": "string",
                "example": "oliver oliver",
                "required": true
            },
            "username": {
                "type": "string",
                "example": "Oliver",
                "required": true
            },
            "email": {
                "type": "string",
                "format": "email",
                "example": "oliver_escobar@mailinator.com",
                "required": true
            },
            "type": {
                "type": "string",
                "example": "Admin",
                "enum": [
                    "Admin",
                    "Reviewer"
                ],
                "required": true
            },
            "role": {
                "type": "string",
                "example": "Admin",
                "enum": [
                    "Admin",
                    "OCR Specialist",
                    "OCR Auditor",
                    "RA Coder",
                    "RA Auditor"
                ],
                "required": true
            },
            "audit_frequency": {
                "type": "string",
                "example": "0%",
                "enum": [
                    "0%",
                    "5%",
                    "25%",
                    "50%",
                    "75%",
                    "100%"
                ]
            }
        }
    Returns:
        "200": { user_id: "5e8a6de0db1031ac2e224e57",
                message: "{USER EMAIL} is created, email is sent"}
        or
        "400": { error: "Some Required Value missed" }
        or
        "409": { error: "Account is already exist." }
        or
        "500": { error: "python error" }
    """
    required = [const.USER_ROLE, const.USER_TYPE, const.EMAIL, const.PASSWORD, const.USERNAME]
    user_raw = request.json
    user_raw[const.PASSWORD] = generate_secure_password(const.PASSWORD_LENGTH)
    if not all([user_raw.get(k) for k in required]):
        return make_response({ERROR: const.NO_REQUIRED_FIELD}, status.HTTP_400_BAD_REQUEST)
    try:
        new_user = add_user(user_raw)

        if new_user:
            send_email(new_user[const.USERNAME], new_user[const.EMAIL], user_raw[const.PASSWORD])
            return make_response(
                {
                    MESSAGE: str(new_user[const.EMAIL]) + const.CREATED,
                    const.USER_ID: str(new_user["_id"])
                }, status.HTTP_200_OK)
        return make_response({ERROR: const.ACCOUNT_EXIST}, status.HTTP_409_CONFLICT)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)


def delete_user_response(user_id: str):
    """
    Update the status of a user to "deleted"
    Args:
        user_id: string

    Returns:
        "200", {message: "Object id"}
        or
        "500", {error: "python error"}
    """
    try:
        deleted = change_status_user({const.MONGO_ID: ObjectId(user_id)}, const.DELETED)
        return make_response({MESSAGE: str(user_id)}, status.HTTP_200_OK)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)


def update_user_response(user_id: str, request: Request):
    """
    Update user based on request values.
    Args:
        user_id: string
        request: string

    Returns:
        200, { message: updatedExisting}
        or
        409, { error: "Update value already exists"}
        or
        500, { error: "python error"}
    """
    try:
        matched = update_user(user_id, request.json)
        return make_response({MESSAGE: MONGO_UPDATED}, status.HTTP_200_OK)
    except errors.DuplicateKeyError:
        return make_response({ERROR: const.DUPLICATE_ERROR}, status.HTTP_409_CONFLICT)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_400_BAD_REQUEST)
