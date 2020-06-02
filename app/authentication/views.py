from datetime import timedelta, datetime
from string import Template
from typing import Dict

import jwt
from flask import jsonify, Request, redirect, make_response
from flask_api import status
from flask_jwt_extended import create_access_token
from flask_mail import Message
import authentication.constants as const
from authentication.models import get_user, update_user_password, get_users, get_users_id, update_info, get_user_without_password
from constants import *
from logger import AuthenticationLogger as logger
from manage import app, mail
from manage import bcrypt
import re
from pymongo.errors import CursorNotFound, DuplicateKeyError, CollectionInvalid, ConnectionFailure

from manage import user_collection
from bson.objectid import ObjectId
import datetime 

regex = '^[a-z0-9]+[\._]?[a-z0-9]+[@]\w+[.]\w{2,3}$'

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
    if not auth or not auth.username or not auth.password:
        logger.info("Username or email or password not found in request.")
        return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED

    # Identify this input username is a email or username
    if re.search(regex, auth.username):
        user = get_user({const.EMAIL: auth.username})
    else:
        user = get_user({const.LOGIN: auth.username})

    if not user:
        logger.error(
            "No User or email found against the provided username. Please verify the credentials again!"
        )
        return jsonify(NOT_VERIFIED), status.HTTP_401_UNAUTHORIZED

    print(user)
    if bcrypt.check_password_hash(user[const.PASSWORD], auth.password):
        token = create_access_token(
            identity=str(user[const.MONGO_ID]),
            user_claims= {const.TYPE: user[const.TYPE], const.ROLE: user[const.ROLE]},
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
                    const.TYPE: user[const.TYPE],
                    const.ROLE: user[const.ROLE],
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


def get_message_body(username: str, user_email: str) -> Template:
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
    reset_password_link = f"{app.config.get(const.RESET_PASSWORD_LINK)}?token={token}"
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
        sender=app.config.get(const.MAIL_SENDER),
        recipients=[user_email],
    )
    msg.html = get_message_body(username, user_email)
    msg.msgId = msg.msgId.split(const.MSG_ID_SEPARATOR)[0] + const.SYSTEM_NAME
    mail.send(msg)


def forgot_password_response(request: Request) -> (str, int):
    """
    :param request:
        This function will take username from the user and then check if the user is valid.
        If user is valid, then get his email and send him reset_password link on that email
        which will have expiry time.
    :return:
    """
    user_email = request.form.get(const.EMAIL)
    user = get_user({const.EMAIL: user_email})
    if not user:
        logger.error(
            "No User found against the provided username. Please verify the credentials again!"
        )
        return const.INVALID_USER_RESPONSE, status.HTTP_403_FORBIDDEN
    send_email(user[const.LOGIN], user_email)
    return "Email Sent Success", status.HTTP_200_OK


# def reset_password_view(request: Request) -> (str, Dict[str, str or bool]):
#     """
#     :param request:
#     This function gets the token for the request and then decode that token and extract the username and expiry time
#     from the token. Then it checks if the expiry time is not less than the current time. If not we return the
#     reset password template along with True response.
#     If at any point the token seems to appear invalid, we return the False response indicating that link might have
#     expired or is invalid.
#     :return:
#     """
#     if not request.values.get(const.TOKEN):
#         data = const.EXPIRED_LINK_RESPONSE
#     else:
#         try:
#             data = jwt.decode(
#                 request.values[const.TOKEN], app.config.get(const.RESET_PASSWORD_KEY)
#             )
#         except:
#             return const.RESET_PASSWORD_HTML, const.EXPIRED_LINK_RESPONSE

#         if const.EMAIL and const.EXPIRY_TIME not in data.keys():
#             data = const.EXPIRED_LINK_RESPONSE
#         else:
#             email, expiry_time = data[const.EMAIL], data[const.EXPIRY_TIME]
#             expiry_time = datetime.strptime(expiry_time, const.DATETIME_FORMAT)
#             data = dict(response=True, email=email)
#             if datetime.now() > expiry_time:
#                 data = const.EXPIRED_LINK_RESPONSE

#     return const.RESET_PASSWORD_HTML, data


def reset_password_response(request):
    """
    :param request:
    This view just takes the email and password and reset the password against the email provided and then redirects
    to the homepage_url
    :return:
    """
    user_email = request.form.get(const.EMAIL)
    password = request.form.get(const.PASSWORD)
    if not is_valid(str(password)):
        return 'Password Not Valid', status.HTTP_403_FORBIDDEN
    update_user_password(user_email, password)
    return 'Password Reset Successed', status.HTTP_202_ACCEPTED

def is_valid(password):
    special = re.compile('[@_!#$%^&*()<>?/\|}{~:]')
    upper = re.compile(r'.*[A-Z]+')
    return special.search(password) != None and upper.match(password) and len(password) >= 8




regex = '^[a-z0-9]+[\._]?[a-z0-9]+[@]\w+[.]\w{2,3}$'



def get_users_response():
    '''
    This function will return all the users' info in user collection in a json file
    except password
    '''
    return get_users(), status.HTTP_200_OK

def get_user_response(id):
    '''
    :param id:

    find the user with specific id and return its info in json
    '''
    userlist = get_users_id()
    if id not in userlist:
        return 'ID Not found', status.HTTP_404_NOT_FOUND
    try:
        user = get_user_without_password({const.ID: ObjectId(id)})
        return user, status.HTTP_200_OK
    except CursorNotFound as e:
        return make_response({ERROR: str(e)}, status.HTTP_404_NOT_FOUND)
    except ConnectionFailure as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)
    

def remove_user_response(id):
    '''
    :param id:
    find the user with specific id and remove it from the user collection
    '''
    userlist = get_users_id()
    if id not in userlist:
        return 'ID Not found', status.HTTP_404_NOT_FOUND
    try:
        user_collection.delete_many({const.ID: ObjectId(id)})
        return 'Deleted a User!', status.HTTP_200_OK
    except CursorNotFound as e:
        return make_response({ERROR: str(e)}, status.HTTP_404_NOT_FOUND)
    except ConnectionFailure as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)

def add_user_response(request: Request):
    '''
    :param request:
    read the info from request, check if it's valid for creating a user.
    create user if user_name and email is valid and not been used. 

    '''
    user = {}
    user[const.FULLNAME] = str(request.json.get(const.FULLNAME, ''))
    user[const.FIRSTNAME] = str(request.json.get(const.FIRSTNAME, ''))
    user[const.LASTNAME] = str(request.json.get(const.LASTNAME, ''))
    user[const.USERNAME] = str(request.json.get(const.USERNAME, ''))
    user[const.EMAIL] = str(request.json.get(const.EMAIL, ''))
    user[const.CREATED] = str(datetime.datetime.now())
    user[const.ROLE] = str(request.json.get(const.ROLE, ''))
    user[const.TYPE] = str(request.json.get(const.TYPE, ''))
    user[const.CHART] = [] if user[const.ROLE] == 'Reviewer' else None
    
    if user[const.USERNAME] == '':
        return 'You need a username', status.HTTP_400_BAD_REQUEST

    if is_duplicate(const.USERNAME, user[const.USERNAME]):
        return 'Username has been used', status.HTTP_400_BAD_REQUEST
    
    if not re.search(regex, user[const.EMAIL]):
        return 'Invalid Email', status.HTTP_400_BAD_REQUEST

    if is_duplicate(const.EMAIL, user[const.EMAIL]):
        return 'Email has been used', status.HTTP_400_BAD_REQUEST
        
    if user[const.TYPE] not in const.TYPE_LIST:
        return 'Invalid Type for current user, user type has to be one of these: Admin, Reviewer', status.HTTP_403_FORBIDDEN

    if user[const.ROLE] not in const.ROLE_LIST_ADMIN:
        return 'Invalid Role for current user, user type has to be one of these: Admin, OCR Specialist, OCR Auditor, RA Coder, RA Auditor', status.HTTP_403_FORBIDDEN
    
    if user[const.TYPE] != 'Admin' and user[const.ROLE] == 'Admin':
        return 'Invalid Role for current user type', status.HTTP_403_FORBIDDEN

    user_collection.insert_one(user)
    send_email(user['user_name'], user['email'])

    return 'Inserted a User!', status.HTTP_201_CREATED

def edit_user_admin_response(request: Request):
    '''
    :param request:
    find the user using ID provided in request,
    Update all the information inside the request to the specific ID 
    except password
    '''
    id = request.json.get(const.ID, '')
    if not ObjectId.is_valid(id):
        return 'Id is not valid', status.HTTP_400_BAD_REQUEST

    try:
        user = user_collection.find({const.ID: ObjectId(id)})   
    except CursorNotFound as e:
        return make_response({ERROR: str(e)}, status.HTTP_404_NOT_FOUND)

    update_list = request.json
    update_list.pop(const.ID)

    
    for item in update_list:
        if item not in const.EDIT_WHITE_LIST_ADMIN:
            return 'You cannot update ' + str(item) + ' in edit user API', status.HTTP_404_NOT_FOUND
        update_info(id, item, update_list[item])
    return 'User updated', status.HTTP_202_ACCEPTED

def edit_user_reviewer_response(current_user, request: Request):
    '''
    :param current user id:
    :param request:
    find the user using ID provided in request,
    Update all the information inside the request to the specific ID 
    except password
    '''
    user = get_user({const.ID: ObjectId(current_user)})

    update_list = request.json
    if const.ID in update_list:
        update_list.pop(const.ID)
    
    for item in update_list:
        if item not in const.EDIT_WHITE_LIST_REVIEWER:
            return 'You cannot update ' + str(item) + ' in edit user API', status.HTTP_404_NOT_FOUND
        update_info(current_user, item, update_list[item])    
    return 'User updated', status.HTTP_202_ACCEPTED

def is_duplicate(key, value):
    '''
    :param key:
    :param value:
    check if any user's key is same as the new user's key value
    '''
    for info in user_collection.find({}, {key: 1}):
        print(info[key])
        if info[key] == value:
            return True
    return False

def role_validate(value, type, role):
    '''
    :param value:
    :param type:
    :param role:
    if the type is admin, all the roles in the role_list_admin is valid for update.
    if the type is reviewer, all the roles in the role_list_reviewer is valid for update.
    '''
    if type == 'Admin':
        return value in const.ROLE_LIST_ADMIN
    else:
        return value in const.ROLE_LIST_REVIEWER

def validate(key, value, type, role):
    '''
    :param key:
    :param value:
    check if the values for update is valid based on the current user's role and type
    '''
    if key == "username":
        if is_duplicate(key, value):
            return False
        if value == '':
            return False
        return True

    if key == 'role':
        if not role_validate(value, type, role):
            return False
        
