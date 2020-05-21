import logging as log
import logging.handlers as handlers
import os
import sys
import unittest
from datetime import datetime
from typing import Dict
from flask import Flask, jsonify, redirect, url_for, render_template, request
from flask_api import status
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from flask_script import Manager
from flask_mail import Mail
from flask_admin import Admin, AdminIndexView
from flask_admin.form import Select2Widget
from flask_admin.contrib.pymongo import ModelView, filters
from flask_login import UserMixin, LoginManager, current_user, login_user, logout_user
from wtforms import form, fields
from bson.objectid import ObjectId
import json

from pymongo import MongoClient

import constants as const
from config import Config


def create_app():
    flask_app = Flask(__name__)
    flask_app.config.from_object(Config)
    mongo_client = MongoClient(
        flask_app.config.get(const.MONGO_IP), flask_app.config.get(const.MONGO_PORT)
    )
    return flask_app, mongo_client


app, mongo = create_app()

# Initialize Database
microservice_db = mongo[app.config.get(const.MICROSERVICE_DB)]
user_collection = microservice_db['users']
batch_collection = microservice_db['batchs']
chart_collection = microservice_db['charts']

user_id_list = [str(user['_id']) for user in user_collection.find()]

# Initialize JWT Manager
app.config["JWT_SECRET_KEY"] = const.SECRET_KEY
jwt = JWTManager(app)

# Initialize Flask Bcrypt
bcrypt = Bcrypt(app)

# Initialize Flask Manager
manager = Manager(app)

# Initialize Flask Mail
mail = Mail(app)
app.app_context().push()
current_date = datetime.now().strftime("%m_%d_%Y")
file_handler = handlers.RotatingFileHandler(f"{const.LOG_FILENAME}_{current_date}.log")
file_handler.setFormatter(log.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
stdout_handler = log.StreamHandler(stream=sys.stdout)
stdout_handler.setFormatter(log.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
app.logger.handlers = [file_handler, stdout_handler]
app.logger.setLevel(app.config.get(const.LOG_LEVEL))


class UserForm(form.Form, UserMixin):
    full_name = fields.TextField('Full_Name')
    first_name = fields.TextField('First_Name')
    last_name = fields.TextField('Last_Name')
    user_name = fields.TextField('User_Name')
    created_at = fields.DateTimeField('created_at')
    email = fields.TextField('Email')
    role = fields.SelectField(u'Role', choices = [
        ('Admin', 'Admin'), 
        ('OCR Specialist', 'OCR Specialist'), 
        ('OCR Auditor', 'OCR Auditor'), 
        ('RA Coder', 'RA Coder'), 
        ('RA Auditor', 'RA Auditor')
    ])
    type = fields.SelectField(u'Type', choices = [
        ('Admin', 'Admin'),
        ('Auditor', 'Auditor')
    ])
    password = fields.TextField('Password')
    token = fields.TextField('Token')


class UserView(ModelView):
    column_list = ('_id', 
                'full_name', 
                'first_name', 
                'last_name', 
                'user_name', 
                'email', 
                'created_at', 
                'role',
                'type',
    )
    column_sortable_list = ('_id', 
                'full_name', 
                'first_name', 
                'last_name', 
                'user_name', 
                'email', 
                'created_at', 
                'role',
                'type',
    )

    form = UserForm

# Batch view
class BatchForm(form.Form):
    status = fields.TextField('Status')
    received_at = fields.DateTimeField('Received_at')
    charts = fields.IntegerField('Charts')
    pages = fields.IntegerField('Pages')
    type = fields.TextField('Type')
    priority = fields.TextField('Priority')


class BatchView(ModelView):
    column_list = ('status', 'received', 'charts', 'pages', 'type', 'priority')
    column_sortable_list = ('status', 'received', 'charts', 'pages', 'type', 'priority')

    column_filters = (filters.FilterEqual('name', 'Name'),
                      filters.FilterNotEqual('name', 'Name'),
                      filters.FilterLike('name', 'Name'),
                      filters.FilterNotLike('name', 'Name'),
                      filters.BooleanEqualFilter('status', 'Status'))

    column_searchable_list = ('_id', 'status', 'type')

    form = BatchForm

# Chart view
class ChartForm(form.Form):
    name = fields.TextField('Name')
    user_id = fields.SelectField('User ID', widget=Select2Widget())
    reviewed_at = fields.DateTimeField('Reviewed_at')
    batch_id = fields.SelectField('Batch ID', widget=Select2Widget())
    tags = fields.IntegerField('Tags')
    pages = fields.IntegerField('Pages')
    type = fields.TextField('Type')
    priority = fields.TextField('Priority')
    comments = fields.TextField('Comments')


class ChartView(ModelView):
    column_list = ('name', 'user_id', 'reviewed_at', 'batch_id', 'tages','pages', 'type', 'priority', 'comments')
    column_sortable_list = ('name', 'user_id', 'reviewed_at', 'batch_id', 'tages','pages', 'type', 'priority', 'comments')

    column_filters = (filters.FilterEqual('name', 'Name'),
                      filters.FilterNotEqual('name', 'Name'),
                      filters.FilterLike('name', 'Name'),
                      filters.FilterNotLike('name', 'Name'),
                      filters.BooleanEqualFilter('status', 'Status'))

    column_searchable_list = ('_id', 'name', 'type', 'user_id', 'batch_id')

    form = ChartForm

# Initialize Flask Admin
admin = Admin(app)
admin.add_view(UserView(user_collection, 'User'))
admin.add_view(BatchView(batch_collection, 'Batch'))
admin.add_view(ChartView(chart_collection, 'Chart'))

# Get All users API
@app.route('/get-users', methods=['GET'])
def get_users():
    l = []
    for user in user_collection.find({}):
        id = user.pop('_id')
        user['_id'] = str(id)
        l.append(user)
    return jsonify(l)

@app.route('/get-user/<id>', methods=['GET'])
def get_user(id):
    if id not in user_id_list:
        return '<h1>id not in the database</h1>'
    user = user_collection.find_one({'_id': ObjectId(id)})
    id = user.pop('_id')
    user['_id'] = str(id)
    return jsonify(user)

@app.route('/remove-user', methods=['GET', 'DELETE'])
def remove_user(id):
    if request.type == 'DELETE':
        id = request.data.id
        if id in user_id_list:
            user_collection.delete_many({'_id': ObjectId(id)})
            user_id_list.remove(id)
            return '<h1>Deleted a User!</h1>'
        else:
            return '<h1>id not in the database</h1>'
    else:
        return '<h1>You need DELETE method to remove user!</h1>'

@app.route('/add-user', methods=['GET', 'POST'])
def add_user():
    if request.method == 'POST':
        user = {}
        user['full_name'] = str(request.data.get('full_name', ''))
        user['first_name'] = str(request.data.get('first_name', ''))
        user['last_name'] = str(request.data.get('last_name', ''))
        user['user_name'] = str(request.data.get('user_name', ''))
        user['email'] = str(request.data.get('email', ''))
        user['created_at'] = str(request.data.get('created_at', ''))
        user['role'] = str(request.data.get('role', ''))
        user['type'] = str(request.data.get('type', ''))
    
        user_collection.insert_one(user)
        id = user_collection.find().sort({"_id" : -1}).limit(1)
        user_id_list.append(id)
        return '<h1>Inserted a User!</h1>' + "<h1>" + str(id) + "</<h1>"
    return '<h1>You need a POST request to add user!</h1>'

@app.route('/edit-user', methods=['GET', 'PUT'])
def edit_user():
    if request.method == 'PUT':
        id = str(request.data.get('_id', ''))
        if id not in user_collection:
            return '<h1>Id is not in the database</h1>'
        
        

@jwt.invalid_token_loader
def my_invalid_token_callback(invalid_token) -> (str, int):
    """
    :param invalid_token:

    This functions overrides the default
    behavior of JWT and returns user friendly response against
    an invalid token.

    :return json_response, status:
    """

    app.logger.error(
        f"Workflow - Authentication - Invalid Token provided by user."
        f" Please check your token and try again."
    )
    return jsonify(const.INVALID_TOKEN), status.HTTP_401_UNAUTHORIZED


@jwt.expired_token_loader
def expired_token_callback(expired_token: Dict[str, str]) -> (str, int):
    """
       :param expired_token:

       This functions overrides the default
       behavior of JWT and returns user friendly response against
       an expired token.

       :return json_response, status:
    """
    app.logger.error(
        f"Workflow - Authentication - Token has expired for user "
        f"with id {expired_token['identity']}. "
        f"Please re login and get a new token..."
    )
    return jsonify(const.TOKEN_EXPIRED), status.HTTP_401_UNAUTHORIZED


@manager.command
def run():
    """
    Main Function that starts the Flask App.
    """
    app.run(
        debug=app.config.get(const.DEBUG),
        host=app.config.get(const.HOST_IP),
        port=app.config.get(const.HOST_PORT),
    )


@manager.command
def test():
    """
    Runs all test Cases with this manager command
    """
    base_path = os.getcwd()
    suite = unittest.TestSuite()
    print("#" * 40)
    for directory in os.listdir(base_path):
        if os.path.isdir(directory):
            try:
                suite.addTests(
                    unittest.TestLoader().discover(
                        f"{base_path}/{directory}/tests", pattern="test*.py"
                    )
                )
                print(f"Found test cases in {directory} directory")
            except:
                print(f"No tests in {directory} directory")
            finally:
                print("#" * 40)
    print("Executing all test cases now...")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful():
        print(f"Successfully executed all tests in all directories")
        return 0
    return 1


if __name__ == "__main__":
    """
    Register all the Apps Routes and Run Flask Manager 
    against provided parameters.
    """
    from authentication import controller as authentication_contoller
    from login_configurations import controller as login_configuration_controller
    from configurations import controller as configuration_controller
    from global_metadata import controller as global_metadata_controller
    from patient import controller as patient_controller
    from local_metadata import controller as local_metadata_controller
    from save_page import controller as save_page_controller
    from workflow_mangement_view import controller as workflow_mangement_view_controller
    from ocr import controller as ocr_controller
    from encounter import controller as encounter_controller
    from customer import controller as customer_controller
    from workflow import controller as workflow_controller
    from encounter import controller as encounter_controller
    from icd import controller as icd_controller
    from nlp import controller as nlp_controller
    from admin import controller as admin_controller

    # Initialize Routes
    app.register_blueprint(customer_controller.customer, url_prefix="/customer")
    #app.register_blueprint(admin_controller.admin)
    app.register_blueprint(workflow_controller.workflow, url_prefix="/workflow")
    app.register_blueprint(
        authentication_contoller.auth,
        url_prefix="/auth"
    )
    app.register_blueprint(
        login_configuration_controller.login_config, url_prefix="/user-config"
    )
    app.register_blueprint(configuration_controller.config, url_prefix="/config")
    app.register_blueprint(
        global_metadata_controller.global_metadata, url_prefix="/global-metadata"
    )
    app.register_blueprint(patient_controller.patient, url_prefix="/patient")
    app.register_blueprint(
        local_metadata_controller.local_metadata, url_prefix="/local-metadata"
    )
    app.register_blueprint(save_page_controller.save_page, url_prefix="/save")
    app.register_blueprint(
        workflow_mangement_view_controller.update_workflow, url_prefix="/patient-status"
    )

    app.register_blueprint(ocr_controller.ocr, url_prefix="/ocr")
    app.register_blueprint(encounter_controller.encounter, url_prefix="/encounter")

    app.register_blueprint(icd_controller.icd, url_prefix="/icd")
    app.register_blueprint(nlp_controller.nlp, url_prefix="/nlp")

    manager.run()
