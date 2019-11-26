from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as const
from manage import app
from login_configurations.views import login_configurations

auth = Blueprint("login_configuration", __name__)

@auth.route("/getLoginConfigurations/<user_id>", methods=[const.GET])
@jwt_required
def get_login_configurations(user_id):
    return login_configurations(user_id)
