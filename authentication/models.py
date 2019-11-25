import constants as const
from manage import db


def get_all_users():
    return db[const.USERS_COLLECTION].find()


def get_user(key_arg):
    try:
        print(key_arg)
        print(record for record in db[const.USERS_COLLECTION].find())
        user = db[const.USERS_COLLECTION].find_one(key_arg)
        return user
    except AttributeError:
        return None


def update_user(query_arg, changes):
    db[const.USERS_COLLECTION].update_one(
        query_arg,
        {
            const.SET: changes
        }
    )
