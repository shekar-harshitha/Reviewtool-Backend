from typing import Dict
import authentication.constants as const
import constants as constants
from manage import microservice_db, bcrypt, user_collection
from flask import jsonify
from bson.objectid import ObjectId

def get_users_id():
    '''
    This function will return all the users' id in the user collection in a list
    
    '''
    user_id = []
    for user in user_collection.find({}):
        id = user.pop(const.ID)
        user_id.append(str(id))
    return user_id

def get_users():
    '''
    This function will return all the users' info in user collection in a json file
    except password
    '''
    user_list = []
    for user in user_collection.find({}):
        id = user.pop(const.ID)
        if const.PASSWORD in user:
            user.pop(const.PASSWORD)
        user[const.ID] = str(id)
        user_list.append(user)
    return jsonify(user_list)

def get_user(key_arg) -> (Dict[str, str] or None):
    """
    :param key_arg:
    Takes an input key value pair and search the users database against that kay value pair and returns the record.
    :return:
    """
    user = user_collection.find_one(key_arg)
    return user

def get_user_without_password(key_arg) -> (Dict[str, str] or None):
    user = user_collection.find_one(key_arg)
    id = user.pop(const.ID)
    if const.PASSWORD in user:
        user.pop(const.PASSWORD)
    user[const.ID] = str(id)
    return jsonify(user)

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

def update_info(id, key, value):
    """
    :param user_id:
    :param key:
    :param value:
    Takes the user id, key and value to update the user's key into that value and update it in database.
    :return:
    """
    user_collection.update({const.ID: ObjectId(id)}, {"$set": {key: value}})
