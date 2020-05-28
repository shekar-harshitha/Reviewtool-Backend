from flask import jsonify, Request
from manage import user_collection
from bson.objectid import ObjectId
from authentication.views import send_email
import re
import json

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
        return 'User ID not found', 400

    user = user_collection.find_one({'_id': ObjectId(id)})
    id = user.pop('_id')
    user.pop('password')
    user['_id'] = str(id)
    return jsonify(user), 200

def remove_user_response(id):
    user_id_list = get_users_id()
    if str(id) in user_id_list:
        user_collection.delete_many({'_id': ObjectId(id)})
        return 'Deleted a User!', 200
    else:
        return 'User ID not found', 400

def add_user_response(request: Request):
    user = {}
    user['full_name'] = str(request.json.get('full_name', ''))
    user['first_name'] = str(request.json.get('first_name', ''))
    user['last_name'] = str(request.json.get('last_name', ''))
    user['user_name'] = str(request.json.get('user_name', ''))
    user['email'] = str(request.json.get('email', ''))
    user['created_at'] = str(request.json.get('created_at', ''))
    user['role'] = str(request.json.get('role', ''))
    user['type'] = str(request.json.get('type', ''))
    user['password'] = str(request.json.get('password', ''))
    user['chart_list'] = [] if user['role'] == 'Reviewer' else None
    
    if user['user_name'] == '':
        return 'Invalid Username', 400
    
    if not re.search(regex, user['email']):
        return 'Invalid Email', 400

    if user['type'] != 'Admin' and user['role'] == 'Admin':
        return 'Invalid Role for current user type', 403
    print(user)
    user_collection.insert_one(user)
    #send_email(user['user_name'], user['email'])

    return 'Inserted a User!', 201

def edit_user_response(request: Request):
    user = user_collection.find({'_id': ObjectId(request.json.get('_id', ''))})
    if not user:
        return 'Id is not in the database', 404
    else:
        update_list = request.json
        id = update_list.pop('_id')
        
        for item in update_list:
            user_collection.update({'_id': ObjectId(id)}, {"$set": {item: update_list[item]}})
        return 'user updated', 200

# def check_duplicate(key, value):
#     for user in user_collection.find({}):
#         user_val = user.pop(key)
#         if user_val == value:
#             return True
#         # if user[key] == value:
#         #     return True
#     return False