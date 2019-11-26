from datetime import datetime
from functools import wraps

import jwt
from bson import ObjectId
from flask import jsonify, request
from flask_api import status

import constants as const
from constants import *
from manage import app, db


# token decorator
def token_required(f):
    @wraps(f)
    def auth_decorator(*args, **kwargs):

        if const.AUTHORIZATION in request.headers:
            token = request.headers[const.AUTHORIZATION]
            token = token.replace("Bearer ", "")
        else:
            return jsonify(INVALID_TOKEN), status.HTTP_401_UNAUTHORIZED

        try:
            decoded_token = jwt.decode(token, app.config.get(const.SECRET_KEY))
            if (
                datetime.strptime(decoded_token["expiry_time"], "%m-%d-%Y %HH:%MM")
                < datetime.now()
            ):
                return jsonify(TOKEN_EXPIRED), status.HTTP_401_UNAUTHORIZED
            if db[const.USERS_COLLECTION].find_one(
                {MONGO_ID: ObjectId(decoded_token[MONGO_ID])}
            ):
                return f(*args, **kwargs)
            else:
                return jsonify(INVALID_TOKEN), status.HTTP_401_UNAUTHORIZED
        except:
            return jsonify(INVALID_TOKEN), status.HTTP_401_UNAUTHORIZED

    return auth_decorator
