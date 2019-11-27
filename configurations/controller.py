from flask import request, Blueprint

import configurations.constants as const
from configurations.views import get_configurations_view
from constants import GET

config = Blueprint(const.BLUEPRINT_NAME, __name__)


@config.route("/configurations/<service>", methods=[GET])
def get_configurations(service):
    """
    Get Configurations API Call
    :return: json response,status
    """
    return get_configurations_view(request, service)
