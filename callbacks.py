from flask import jsonify
from flask_api import status

import constants as const
from manage import jwt


@jwt.invalid_token_loader
def my_invalid_token_callback(invalid_token: str) -> (str, int):
    """
    :param invalid_token:

    This functions overrides the default behavior of JWT and returns user friendly response against
    an invalid token.

    :return json_response, status:
    """
    return jsonify(const.INVALID_TOKEN), status.HTTP_401_UNAUTHORIZED


@jwt.expired_token_loader
def expired_token_callback(expired_token: str) -> (str, int):
    """
       :param expired_token:

       This functions overrides the default behavior of JWT and returns user friendly response against
       an expired token.

       :return json_response, status:
    """
    return jsonify(const.TOKEN_EXPIRED), status.HTTP_401_UNAUTHORIZED
