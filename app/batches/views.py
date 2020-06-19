from flask import Request, jsonify, make_response
from typing import Dict
from datetime import datetime
from flask_api import status
import batches.constants as const
from constants import *
from pymongo import errors
import json
from manage import microservice_db
from bson.objectid import ObjectId
from batches.models import (
    get_batches, 
    get_batch,
    update_batch
)
from pymongo.errors import (
    CollectionInvalid, 
    ConnectionFailure, 
    CursorNotFound
)


class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)

        if isinstance(o, datetime):
            if o.utcoffset() is not None:
                o = o - o.utcoffset()
            return o.strftime("%Y-%m-%d")
        return json.JSONEncoder.default(self, o)

def get_batches_response() -> list:
    '''
    return the batches in a json list 
    '''
    try:
        batches = get_batches()
        batches = JSONEncoder().encode(batches)
        return batches, status.HTTP_200_OK
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_404_NOT_FOUND)

def get_batch_response(batch_id) -> (str, {str, str or bool}):
    """
        Get batch data against batch object Id
    """
    try:
        obid = ObjectId(batch_id)
        batch_data = get_batch(obid)
        batch_data = JSONEncoder().encode(batch_data)
        return batch_data, status.HTTP_200_OK
    except TypeError:
        return make_response({ERROR: const.BATCH_ID_NOT_FOUND}, status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_404_NOT_FOUND)

def update_batch_response(request: Request):
    try:
        matched = update_batch(request.json)
        return make_response({MONGO_UPDATED: matched}, status.HTTP_202_ACCEPTED)
    except ValueError as e:
        return make_response({ERROR: str(e)}, status.HTTP_404_NOT_FOUND)
    except errors.DuplicateKeyError as e:
        return make_response({ERROR: const.DUPLICATE_ERROR}, status.HTTP_409_CONFLICT)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_400_BAD_REQUEST)