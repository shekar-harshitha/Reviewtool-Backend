from flask import request, Blueprint
# from flask_jwt_extended import jwt_required
import constants as const
from configurations.views import get_configurations_view

config = Blueprint("configuration", __name__)


@config.route("/configurations/<service>", methods=[const.GET])
# @jwt_required
def get_configurations(service):
    """
    Get Configurations API Call
    :return: json response,status
    """
    return get_configurations_view(request, service)
