from flask import request, Blueprint, render_template, jsonify
import os
from manage import app, user_collection
from flask_admin import Admin
from flask_login import UserMixin, LoginManager, current_user
from bson.objectid import ObjectId
from flask_jwt_extended import jwt_required


from administrator.models import admin_required
import administrator.constants as admin_const
import constants as const
from administrator.views import (
    get_users_response,
    get_user_response,
    remove_user_response,
    add_user_response,
    edit_user_response
)

administrator = Blueprint(
    "administrator", __name__, template_folder="templates", static_folder="staticfiles"
)

@administrator.route('/get-users', methods=['GET'])
@admin_required
def get_users():
    return get_users_response()

@administrator.route('/get-user/<id>', methods=['GET'])
@admin_required
def get_user(id):
    return get_user_response(id)

@administrator.route('/remove-user/<id>')
@admin_required
def remove_user(id):
    return remove_user_response(id)

@administrator.route('/add-user', methods=['GET', 'POST'])
def add_user(request):
    if request.method == 'POST':
        return add_user_response(request)
    return '<h1>You should use POST method to use this API!</h1>'

@administrator.route('/edit-user', methods=['GET', 'PUT'])
def edit_user(request):
    if request.method == 'PUT':
        return edit_user_response(request)
    return '<h1>You should use PUT method to use this API!</h1>'