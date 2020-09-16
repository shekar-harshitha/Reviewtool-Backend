from flask import Request, make_response
from datetime import datetime
from flask_api import status
import batches.constants as const
from constants import *
import json
from bson.objectid import ObjectId
from batches.models import (
    get_batches, 
    get_batch,
    update_batch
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


def get_batches_response() -> (dict, str):
    """
    Get batches from batch collection as a list.
    Returns: (JSON, HTTP Status)
    """
    try:
        batches = get_batches()
        batches = JSONEncoder().encode(batches)
        return batches, status.HTTP_200_OK
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)


def get_batch_response(batch_id: str) -> (str, {str, str or bool}):
    """
    Get batch From the batch collection by _id.
    Args:
        batch_id: string

    Returns:
        200, batch
        500, python error

    """
    try:
        obid = ObjectId(batch_id)
        batch_data = get_batch(obid)
        batch_data = JSONEncoder().encode(batch_data)
        return batch_data, status.HTTP_200_OK
    except TypeError:
        return make_response({ERROR: const.BATCH_ID_NOT_FOUND}, status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)


def update_batch_response(request: Request):
    """
    Update list of batch
    Args:
        request: list of batches
    Returns:

    """
    try:
        matched = update_batch(request.json)
        return make_response({MESSAGE: MONGO_UPDATED}, status.HTTP_200_OK)
   
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)