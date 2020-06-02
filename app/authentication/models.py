from typing import Dict
import authentication.constants as const
import constants as constants
from manage import microservice_db, bcrypt


def get_user(key_arg) -> (Dict[str, str] or None):
    """
    :param key_arg:
    Takes an input key value pair and search the users database against that kay value pair and returns the record.
    :return:
    """
    user = microservice_db[constants.USERS_COLLECTION].find_one(key_arg)
    return user


def get_users() -> list:

    users = microservice_db[constants.USERS_COLLECTION].find({})
    return list(dict(user) for user in users)


def update_user_password(user_email, password):
    """
    :param user_email:
    :param password:
    Takes the email and username of the user and generates the password hash against the password provided and
    update it in database.
    :return:
    """
    password_hash = bcrypt.generate_password_hash(password).decode(const.UTF_8)
    microservice_db[constants.USERS_COLLECTION].update_one(
        {const.EMAIL: user_email}, {"$set": {const.PASSWORD: password_hash}}
    )
