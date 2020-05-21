from flask import request, Blueprint, render_template, jsonify
import os
from manage import app, admin, user_collection
from flask_admin import Admin
from flask_login import UserMixin, LoginManager, current_user
from flask_sqlalchemy import SQLAlchemy
from flask_admin.contrib.sqla import ModelView
from bson.objectid import ObjectId

import admin.constants as admin_const
import constants as const

admin = Blueprint(
    "admin", __name__, template_folder="templates", static_folder="staticfiles"
)

@admin.route('/get-users', methods=['GET'])
def get_users():
    l = []
    for user in user_collection.find({}):
        user.pop('_id')
        l.append(user)
    return jsonify(l)

@admin.route('/get-user/<id>', methods=['GET'])
def get_user(id):
    l = []
    user = user_collection.find_one({'_id': ObjectId(id)})
    user.pop('_id')
    l.append(user)
    return jsonify(l)

@admin.route('/remove-user/<id>')
def remove_user(id):
    try:
        user_collection.delete_many({'_id': ObjectId(id)})
        return '<h1>Deleted a User!</h1>'
    except Exception:
        return '<h1>' + str(Exception) + '</h1>'
