from flask import request, Blueprint, render_template, jsonify
import os
from manage import app, batch_collection
from bson.objectid import ObjectId

import batches.constants as batches_const
import constants as const

# from batches.views import (
#     login_response,
#     forgot_password_response,
#     reset_password_view,
#     reset_password_response,
# )


batches = Blueprint(
    "batches", __name__, template_folder="templates", static_folder="staticfiles"
)

@batches.route("/get-batches")
def get_batches():
    '''
    return all the batches info from batch collection 
    '''
    l = []
    for batch in batch_collection.find({}):
        id = batch.pop('_id')
        batch['_id'] = str(id)
        l.append(batch)
    return jsonify(l)

@batches.route("/get-batch/<id>")
def get_batch(id):
    '''
    :param id:
    find and return the batch with specific id
    '''
    batch = batch_collection.find_one({'_id': ObjectId(id)})
    batch.pop('_id')
    batch['_id'] = str(id)
    return jsonify(batch)

