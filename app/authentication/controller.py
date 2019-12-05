from flask import request, Blueprint

import app.constants as const
from app.authentication.views import login_helper

auth = Blueprint("authentication", __name__)


@auth.route("/login", methods=[const.POST])
def login() -> (str, int):
    """
    Login API Call
    """
    return login_helper(request)
