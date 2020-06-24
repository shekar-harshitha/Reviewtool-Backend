from flask import request, Blueprint, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity
from manage import app, admin_required

import authentication.constants as auth_const
import constants as const
from authentication.views import (
    login_response,
    forgot_password_response,
    reset_password_view,
    reset_password_response,
    get_users_response,
    get_user_response,
    add_user_response,
    delete_user_response,
    update_user_response,
    change_password_response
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


@auth.route("/forgot-password", methods=[const.POST, const.GET])
def forgot_password() -> (str, int):
    """
    Forgot Password API Call
    """
    if request.method == "GET":
        return render_template(auth_const.FORGOT_PASSWORD_HTML, result={
            const.URL: app.config.get(const.FORGOT_PASSWORD_LINK)})

    response = forgot_password_response(request)
    return render_template(auth_const.FORGOT_PASSWORD_HTML, result=response)


@auth.route("/reset-password", methods=[const.POST, const.GET])
def reset_password() -> (str, int):
    """
    Reset Password API Call
    """
    if request.method == "GET":
        html_page, response = reset_password_view(request)
        response[const.URL] = app.config.get(const.RESET_PASSWORD_LINK)
        return render_template(html_page, result=response)

    return reset_password_response(request)


@auth.route("/get-users", methods=[const.POST, const.GET])
@jwt_required
@admin_required
def get_users() -> (str, int):
    """
    Only Admin type user can require userList
    """
    if request.method == const.GET:
        return get_users_response()


@auth.route("/get-user/<user_id>", methods=[const.GET])
@jwt_required
@admin_required
def get_user(user_id) -> (str, int):
    return get_user_response(user_id)


@auth.route("/add-user", methods=[const.POST])
@jwt_required
@admin_required
def add_user() -> (str, int):
    return add_user_response(request)


@auth.route("/remove-user/<user_id>", methods=[const.DELETE])
@jwt_required
@admin_required
def remove_user(user_id) -> (str, int):
    return delete_user_response(user_id)


@auth.route("/edit-user/<user_id>", methods=[const.PUT])
@jwt_required
@admin_required
def update_user(user_id) -> (str, int):
    return update_user_response(user_id, request)


@auth.route("/change-password", methods=[const.PUT])
@jwt_required
def change_password() -> (str, int):
    identity = get_jwt_identity()
    return change_password_response(identity, request)
