from flask import request, Blueprint, render_template
import os
from manage import app
from flask_jwt_extended import jwt_required, get_jwt_identity
import authentication.constants as auth_const
import constants as const
from authentication.views import (
    login_response,
    forgot_password_response,
    #reset_password_view,
    reset_password_response,
    get_users_response,
    get_user_response,
    remove_user_response,
    add_user_response,
    edit_user_admin_response,
    edit_user_reviewer_response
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


@auth.route("/forgot-password", methods=[const.POST])
def forgot_password() -> (str, int):
    """
    Forgot Password API Call
    """
    # if request.method == "GET":
    #     return forgot_password_response(request)
        # return render_template(auth_const.FORGOT_PASSWORD_HTML, result={
        #     const.URL: app.config.get(const.FORGOT_PASSWORD_LINK)})

    return forgot_password_response(request)
    #return render_template(auth_const.FORGOT_PASSWORD_HTML, result=response)


@auth.route("/reset-password", methods=[const.POST])
def reset_password() -> (str, int):
    """
    Reset Password API Call
    """
    # if request.method == "GET":
    #     html_page, response = reset_password_view(request)
    #     response[const.URL] = app.config.get(const.RESET_PASSWORD_LINK)
    #     return render_template(html_page, result=response)

    return reset_password_response(request)

@auth.route('/get-users', methods=['GET'])
def get_users():
    return get_users_response()

@auth.route('/get-user/<id>', methods=['GET'])
def get_user(id):
    return get_user_response(id)

@auth.route('/remove-user/<id>')
def remove_user(id):
    return remove_user_response(id)

@auth.route('/add-user', methods=['POST'])
def add_user():
    return add_user_response(request)

@auth.route('/edit-user-admin', methods=['POST'])
def edit_user_admin():
    return edit_user_admin_response(request)

@auth.route('/edit-user-reviewer', methods=['POST'])
@jwt_required
def edit_user_reviewer():
    current_user = get_jwt_identity()
    return edit_user_reviewer_response(str(current_user), request)