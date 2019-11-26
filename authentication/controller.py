from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as const
from authentication.views import get_users_helper, login_helper


auth = Blueprint("authentication", __name__)


@auth.route("/login", methods=[const.POST])
def login() -> (str, int):
    """
    Login API Call
    """
    return login_helper(request)


@auth.route("/getUsers", methods=[const.GET])
@jwt_required
def get_users() -> (str, int):
    """
    Get All users API Call
    """
    return get_users_helper()
