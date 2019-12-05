from flask import request, Blueprint, render_template

import app.authentication.constants as auth_const
import app.constants as const
from app.authentication.views import (
    login_response,
    forgot_password_response,
    reset_password_view,
    reset_password_response,
)

auth = Blueprint(
    "authentication", __name__, template_folder="templates", static_folder="staticfiles"
)


@auth.route("/login", methods=[const.POST])
def login() -> (str, int):
    """
    Login API Call
    """
    return login_response(request)


@auth.route("/forgot_password", methods=[const.POST, const.GET])
def forgot_password() -> (str, int):
    """
    Forgot Password API Call
    """
    if request.method == "GET":
        return render_template(auth_const.FORGOT_PASSWORD_HTML, result={})

    response = forgot_password_response(request)
    return render_template(auth_const.FORGOT_PASSWORD_HTML, result=response)


@auth.route("/reset_password", methods=[const.POST, const.GET])
def reset_password() -> (str, int):
    """
    Reset Password API Call
    """
    if request.method == "GET":
        html_page, response = reset_password_view(request)
        return render_template(html_page, result=response)

    return reset_password_response(request)
