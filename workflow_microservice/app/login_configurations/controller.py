from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controller import controller_wrapper
from logger import BaseLogger
import constants as const
from app.login_configurations.views import login_configurations

login_config = Blueprint("login_configurations", __name__)

logger = BaseLogger('Login Configurations Controller')


@login_config.route("/login-configurations/<user_id>", methods=[const.GET])
@jwt_required
@controller_wrapper(logger=logger, msg='Get Login Configurations')
def get_login_configurations(user_id):
    """
    API Call to get the configurations for logged in user
    """
    return login_configurations(user_id)
