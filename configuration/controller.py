from flask import request, Blueprint

import constants as const
from configuration.views import get_configurations_view

config = Blueprint("configuration", __name__)


@config.route("/getConfigurations/<service>", methods=[const.GET])
def get_configurations(service):
    """
    Get Configurations API Call
    :return: json response,status
    """
    return get_configurations_view(request, service)
