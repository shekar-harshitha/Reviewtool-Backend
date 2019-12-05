from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as const
from manage import app
from local_metadata.views import insert_local_metadata, update_local_metadata_service

local_metadata = Blueprint("local_metadata", __name__)


@local_metadata.route("/add-local-metadata", methods=[const.PUT])
#@jwt_required
def add_local_metadata():
    """
    API Call to add the local metadata collection
    """
    return insert_local_metadata(request)


@local_metadata.route("/update-local-metadata", methods=[const.PUT])
#@jwt_required
def update_local_metadata():
    """
    API Call to update the local metadata collection
    """
    return update_local_metadata_service(request)
