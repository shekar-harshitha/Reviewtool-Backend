from typing import Dict

from bson.errors import InvalidId
from marshmallow import ValidationError

from app.models import models_wrapper
from logger import BaseLogger
import app.authentication.constants as const
import constants as constants
from manage import microservice_db, bcrypt
from bson.objectid import ObjectId
from pymongo import ReturnDocument

logger = BaseLogger('Authentication Models')


def login_user(username, password) -> dict or None:
    user = get_user({const.USERNAME: username})
    if (
        user
        and user[const.STATUS] != const.DELETED
        and bcrypt.check_password_hash(user[const.PASSWORD], password)
    ):
        if user[const.STATUS] == const.INACTIVE:
            change_status_user({const.EMAIL: user[const.EMAIL]}, const.ACTIVE)
        return user
    else:
        logger.warning('Unable to Login User', {'username': username})
        return None


def create_dict(old_dict, new_list) -> dict:
    """
    :param old_dict
    :param new_list
    create new dict from old_dict with new key in new_list
    set value as none if new key not exist
    """
    return dict(map(lambda k: (k, old_dict[k] if k in old_dict else None), new_list))


def response_user(user: dict):
    """
    Generate user Object form userDAO object.
    Args:
        user: UserDAO

    Returns: User

    """
    new_user = create_dict(user, [const.EMAIL, const.USER_TYPE, const.USER_ROLE, const.USERNAME,
                                  const.AUDIT_FREQUENCY, const.STATUS])
    new_user[const.FULL_NAME] = user[const.NAME]
    new_user[const.USER_ID] = str(user[const.MONGO_ID])
    new_user[const.CREATION_TIME] = ObjectId(user[const.MONGO_ID]).generation_time.strftime(
        "%m/%d/%Y, %H:%M")
    return new_user


@models_wrapper(logger=logger, msg='Get User By Id')
def get_user(id_by_key: dict) -> (Dict[str, str] or None):
    """
    Query the users collection by <id_by_key> and return the user object.
    Args:
        id_by_key: dict
    Returns: UserDAO
    """
    user = microservice_db[constants.USERS_COLLECTION].find_one(id_by_key)
    return user


@models_wrapper(logger=logger, msg='Get User By Id V2', details=['user_id'])
def get_user_v2(user_id: str) -> (Dict[str, str] or None):
    """
    Query the users collection by _id and return the user object.
    Args:
        user_id: User id
    Returns: UserDAO
    """
    filter = {constants.MONGO_ID: ObjectId(user_id)}
    user = microservice_db[constants.USERS_COLLECTION].find_one(filter)
    return user


@models_wrapper(logger=logger, msg='Get Users')
def get_users() -> list:
    """
    Get all Users from the user collection without status "Deleted".
    Returns: [UserDAO]
    """
    users = microservice_db[constants.USERS_COLLECTION].find(
        {const.STATUS: {const.NE: const.DELETED}})
    return list(dict(user) for user in users)


@models_wrapper(logger=logger, msg='Update User Password Email', details=['user_email'])
def update_user_password_email(user_email, password):
    """
    :param user_email:
    :param password:
    Takes the email and username of the user and generates the password hash against the password
    provided and update it in database.
    :return:
    """
    password_hash = bcrypt.generate_password_hash(password).decode(const.UTF_8)
    microservice_db[constants.USERS_COLLECTION].update_one(
        {const.EMAIL: user_email}, {"$set": {const.PASSWORD: password_hash}}
    )


@models_wrapper(logger=logger, msg='Update User Password By Id', details=['user_id'])
def update_user_password_id(user_id: ObjectId, password: str):
    """
    Generates the password hash against the password provided.
    Updates the user collection matching the _id with user_id and updating the document's password
    field with newly hashed password.
    Args:
        user_id: Object
        password: String

    Returns: None
    """
    password_hash = bcrypt.generate_password_hash(password).decode(const.UTF_8)
    microservice_db[constants.USERS_COLLECTION].update_one(
        {const.MONGO_ID: user_id}, {"$set": {const.PASSWORD: password_hash}}
    )
    return None


@models_wrapper(logger=logger, msg='Add User')
def add_user(user_raw):
    """
    Validate <user_raw> has required UserDAO keys.
    Validate user email does not exist in user collection.
    Insert user into User collection

    Returns UserDAO object if successful or None if users email is found in the users collection.

    Args:
        user_raw: dict

    Returns:
        UserDAO or None

    """
    required = [const.USER_ROLE, const.USER_TYPE, const.EMAIL, const.PASSWORD, const.USERNAME]
    user = get_user({const.EMAIL: user_raw[const.EMAIL]})
    if user and user.get(const.STATUS) != const.DELETED:
        return None

    new_user = create_dict(user_raw, required + [const.NAME])
    if user_raw.get(const.FULL_NAME):
        new_user[const.NAME] = user_raw.get(const.FULL_NAME)

    if user and user.get(const.USERNAME):
        new_user[const.USERNAME] = user.get(const.USERNAME)

    if user_raw.get(const.AUDIT_FREQUENCY):
        new_user[const.AUDIT_FREQUENCY] = user_raw.get(const.AUDIT_FREQUENCY)
    else:
        new_user[const.AUDIT_FREQUENCY] = const.DEFAULT_AUDIT_FREQUENCY

    new_user[const.PASSWORD] = bcrypt.generate_password_hash(user_raw[const.PASSWORD]).decode(
        const.UTF_8)
    new_user[const.STATUS] = const.INACTIVE

    return microservice_db[constants.USERS_COLLECTION].find_one_and_update(
        {const.EMAIL: new_user[const.EMAIL]},
        {const.SET: new_user},
        upsert=True,
        return_document=ReturnDocument.AFTER
    )


@models_wrapper(logger=logger, msg='Change User Status', details=['state'])
def change_status_user(key_arg: dict, state: str) -> (Dict[str, str] or None):
    """
    Updates status of user in the User collection.
    Args:
        key_arg: dict
        state: string

    Returns: dict or None
    """
    return microservice_db[constants.USERS_COLLECTION].update_one(key_arg, {
        const.SET: {const.STATUS: state}})


@models_wrapper(logger=logger, msg='Update User', details=['user_object_id'])
def update_user(user_object_id: str, update_set_raw: dict) -> int:
    """
    Validate update_set_raw is a UserDAO object,
    Update user in user collection by setting update_set_raw as new values
    Args:
        user_object_id: String
        update_set_raw: {
            "email": {
                "type": "string",
                "format": "email",
                "example": "oliver_escobar@mailinator.com"
            },
            "type": {
                "type": "string",
                "example": "Admin",
                "enum": [
                  "Admin",
                  "Reviewer"
                ]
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
                ]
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

    Returns: int

    """
    allowed = [const.EMAIL, const.USER_TYPE, const.USER_ROLE, const.AUDIT_FREQUENCY]
    update_set = dict([(k, update_set_raw[k]) for k in allowed if k in update_set_raw])
    if const.FULL_NAME in update_set_raw:
        update_set[const.NAME] = update_set_raw.get(const.FULL_NAME)
    if not update_set:
        raise ValueError(const.NO_REQUIRED_FIELD)
    else:
        return microservice_db[constants.USERS_COLLECTION].update_one(
            {const.MONGO_ID: ObjectId(user_object_id)},
            {constants.SET: update_set}
        ).matched_count


@models_wrapper(logger=logger, msg='Check is Valid User', details=['user_id'])
def is_valid_user_id(user_id: str, raise_exception: bool = False) -> bool:
    """Validate user_id as a valid user id in the data base"""
    try:
        user_object_id = ObjectId(user_id)
    except InvalidId:
        raise ValidationError(f"{user_id} is not a valid User id.")

    is_valid = microservice_db[constants.USERS_COLLECTION].find(
        {const.MONGO_ID: user_object_id},
        {const.MONGO_ID: 1}
    )
    if is_valid.count():
        return True

    if raise_exception:
        raise ValidationError(f"{user_object_id} is not a valid User id.")

    return False
