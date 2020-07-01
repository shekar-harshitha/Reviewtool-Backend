from typing import Dict
import authentication.constants as const
import constants as constants
from manage import microservice_db, bcrypt
from bson.objectid import ObjectId


def create_dict(old_dict, new_list) -> dict:
    """
    :param old_dict
    :param new_list
    create new dict from old_dict with new key in new_list
    set value as none if new key not exist
    """
    return dict(map(lambda k: (k, old_dict[k] if k in old_dict else None), new_list))


def response_user(m_user):
    new_user = create_dict(m_user, [const.EMAIL, const.USER_TYPE, const.USER_ROLE, const.USERNAME, const.ACCOUNT_FREQUENCY])
    new_user[const.FULL_NAME] = m_user[const.NAME]
    new_user[const.USER_ID] = str(m_user[const.MONGO_ID])
    new_user[const.CREATION_TIME] = ObjectId(m_user[const.MONGO_ID]).generation_time.strftime("%m/%d/%Y, %H:%M")
    return new_user


def get_user(key_arg) -> (Dict[str, str] or None):
    """
    :param key_arg:
    Takes an input key value pair and search the users database against that kay value pair and returns the record.
    :return:
    """
    user = microservice_db[constants.USERS_COLLECTION].find_one(key_arg)
    return user


def get_users() -> list:

    users = microservice_db[constants.USERS_COLLECTION].find({ const.STATUS: { const.NE: const.DELETED} })
    return list(dict(user) for user in users)


def update_user_password_email(user_email, password):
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

def update_user_password_id(user_id, password):
    """
    :param user_id:
    :param password:
    Takes the email and username of the user and generates the password hash against the password provided and
    update it in database.
    :return:
    """
    password_hash = bcrypt.generate_password_hash(password).decode(const.UTF_8)
    microservice_db[constants.USERS_COLLECTION].update_one(
        {const.MONGO_ID: user_id}, {"$set": {const.PASSWORD: password_hash}}
    )


def add_user(user_raw):
    """
    
    """
    required = [const.USER_ROLE, const.USER_TYPE, const.PASSWORD, const.EMAIL, const.USERNAME]
    if all([user_raw.get(k) for k in required]):
        user = create_dict(user_raw, required + [const.NAME])
        user[const.PASSWORD] = bcrypt.generate_password_hash(user[const.PASSWORD]).decode(const.UTF_8)
        if user.get(const.FULL_NAME):
            user[const.NAME] = user[const.FULL_NAME]
        return microservice_db[constants.USERS_COLLECTION].insert_one(user)
    else:
        raise ValueError(const.NO_REQUIRED_FIELD)


def delete_user(user_object_id):
    """
    :param user_object_id:
    Takes the user object id to mark the user's status in mongodb as deleted.
    :return: the number of user has marked as deleted
    """
    return microservice_db[constants.USERS_COLLECTION].update_one(
        {const.MONGO_ID: ObjectId(user_object_id)},
        {constants.SET: {const.STATUS: const.DELETED}}
    ).matched_count


def update_user(user_object_id, update_set_raw):
    allowed = [const.EMAIL, const.USER_TYPE, const.USER_ROLE]
    update_set = dict([(k, update_set_raw[k]) for k in allowed if k in update_set_raw])
    if const.FULL_NAME in update_set_raw:
        update_set[const.NAME]=update_set_raw.get(const.FULL_NAME)
    if not update_set:
        raise ValueError(const.NO_REQUIRED_FIELD)
    else:
        return microservice_db[constants.USERS_COLLECTION].update_one(
            {const.MONGO_ID: ObjectId(user_object_id)},
            {constants.SET: update_set}
        ).matched_count
