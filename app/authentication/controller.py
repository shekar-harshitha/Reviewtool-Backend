from flask import request, Blueprint

import app.constants as const
from app.authentication.views import login_view, forgot_password_view

auth = Blueprint("authentication", __name__)


@auth.route("/login", methods=[const.POST])
def login() -> (str, int):
    """
    Login API Call
    """
    return login_view(request)


@auth.route("/forgot_password", methods=[const.POST])
def forgot_password() -> (str, int):
    """
    Login API Call
    """
    return forgot_password_view(request)
