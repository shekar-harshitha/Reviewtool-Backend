from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as const
from manage import app
from login_configurations.views import login_configurations

login_config = Blueprint("login_configurations", __name__)


@login_config.route("/get-login-configurations/<user_id>", methods=[const.GET])
@jwt_required
def get_login_configurations(user_id):
    """
    API Call to get the configurations for logged in user
    """
    return login_configurations(user_id)
