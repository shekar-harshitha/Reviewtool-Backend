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
            return o.strftime("%m/%d/%Y")
        return json.JSONEncoder.default(self, o)

def get_batches_response() -> list:
    '''
    return the batches in a json list 
    '''
    batches = get_batches()
    batches = JSONEncoder().encode(batches)
    return batches, status.HTTP_200_OK
