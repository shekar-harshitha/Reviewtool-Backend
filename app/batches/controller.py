from flask import request, Blueprint, render_template, jsonify
import os
from manage import app, admin_required
from bson.objectid import ObjectId
from flask_jwt_extended import jwt_required

import batches.constants as batches_const
import constants as const

from batches.views import (
    get_batches_response,
    get_batch_response,
    update_batch_response
)


batches = Blueprint(
    "batches", __name__, template_folder="templates", static_folder="staticfiles"
)

@batches.route("/get-batches", methods=[const.POST, const.GET])
@jwt_required
@admin_required
def get_batches() -> (str, int):
    return get_batches_response()


@batches.route("/get-batch/<batch_id>", methods=[const.POST, const.GET])
@jwt_required
@admin_required
def get_batch(batch_id) -> (str, int):
    '''
    return all the batches info from batch collection 
    '''
    if request.method == const.GET:
        
        return get_batch_response(batch_id)

@batches.route("/edit-batch", methods=[const.PUT])
#@jwt_required
#@admin_required
def update_batch() -> (str, int):
    '''
    use batch id and request to modify the priority in batch
    '''
    return update_batch_response(request)