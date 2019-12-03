from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as const
from manage import app
from global_metadata.views import upsert_global_metadata

global_metadata = Blueprint("global_metadata", __name__)


@global_metadata.route("/add-global-metadata", methods=[const.PUT])
# @jwt_required
def add_global_metadata():
    """
    API Call to upsert the global metadata collection
    """
    return upsert_global_metadata(request)
