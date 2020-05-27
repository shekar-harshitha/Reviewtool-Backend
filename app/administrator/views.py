from flask import jsonify, Request
from manage import user_collection, admin_required
from bson.objectid import ObjectId
from authentication.views import send_email
import re

regex = '^[a-z0-9]+[\._]?[a-z0-9]+[@]\w+[.]\w{2,3}$'

def get_users_id():
    user_id = []
    for user in user_collection.find({}):
        id = user.pop('_id')
        user_id.append(str(id))
    return user_id

def get_users_response():
    user_list = []
    for user in user_collection.find({}):
        id = user.pop('_id')
        user.pop('password')
        user['_id'] = str(id)
        user_list.append(user)
    return jsonify(user_list), 200

def get_user_response(id):
    user_id_list = get_users_id()
    if str(id) not in user_id_list:
        return '<h1>User ID not found</h1>', 204

    user = user_collection.find_one({'_id': ObjectId(id)})
    id = user.pop('_id')
    user.pop('password')
    user['_id'] = str(id)
    return jsonify(user), 200

def remove_user_response(id):
    user_id_list = get_users_id()
    if str(id) in user_id_list:
        user_collection.delete_many({'_id': ObjectId(id)})
        return '<h1>Deleted a User!</h1>', 200
    else:
        return '<h1>User ID not found</h1>', 204

def add_user_response(request: Request):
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
        user['chart_list'] = [] if user['role'] == 'Reviewer' else None
        if user['user_name'] == '':
            return '<h1>Invalid Username</h1>', 204
        
        if not re.search(regex, user['email']):
            return '<h1>Invalid Email</h1>', 204

        if user['type'] != 'Admin' and user['role'] == 'Admin':
            return '<h1>Invalid Role for current user type</h1>', 403

        user_collection.insert_one(user)
        send_email(user['user_name'], user['email'])

        return '<h1>Inserted a User!</h1>' + "<h1>" + str(id) + "</<h1>", 201
    return '<h1>You need a POST request to add user!</h1>', 400

def edit_user_response(request: Request):
    if request.method == 'PUT':
        id = str(request.data.get('_id', ''))
        if id not in user_collection:
            return '<h1>Id is not in the database</h1>', 404