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


def get_colors(key_arg):
    try:
        colors = db[const.COLORS_COLLECTION].find(key_arg)
        return colors
    except AttributeError:
        return None


def get_all_stages():
    try:
        stages = db[const.STAGES_COLLECTION].find()
        return stages
    except AttributeError:
        return None
