from flask import jsonify, Request
from manage import user_collection
from bson.objectid import ObjectId
from authentication.views import send_email
import re
import json

regex = '^[a-z0-9]+[\._]?[a-z0-9]+[@]\w+[.]\w{2,3}$'

def get_users_id():
    '''
    This function will return all the users' id in the user collection in a list
    
    '''
    user_id = []
    for user in user_collection.find({}):
        id = user.pop('_id')
        user_id.append(str(id))
    return user_id

def get_users_response():
    '''
    This function will return all the users' info in user collection in a json file
    except password
    '''
    user_list = []
    for user in user_collection.find({}):
        id = user.pop('_id')
        user.pop('password')
        user['_id'] = str(id)
        user_list.append(user)
    return jsonify(user_list), 200

def get_user_response(id):
    '''
    :param id:

    find the user with specific id and return its info in json
    '''
    user_id_list = get_users_id()
    if str(id) not in user_id_list:
        return 'User ID not found', 400

    user = user_collection.find_one({'_id': ObjectId(id)})
    id = user.pop('_id')
    user.pop('password')
    user['_id'] = str(id)
    return jsonify(user), 200

def remove_user_response(id):
    '''
    :param id:
    find the user with specific id and remove it from the user collection
    '''
    user_id_list = get_users_id()
    if str(id) in user_id_list:
        user_collection.delete_many({'_id': ObjectId(id)})
        return 'Deleted a User!', 200
    else:
        return 'User ID not found', 400

def add_user_response(request: Request):
    '''
    :param request:
    read the info from request, check if it's valid for creating a user.
    create user if user_name and email is valid and not been used. 

    '''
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
        return 'You need a username', 400

    if is_duplicate('user_name', user['user_name']):
        return 'Username has been used', 400
    
    if not re.search(regex, user['email']):
        return 'Invalid Email', 400

    if is_duplicate('email', user['email']):
        return 'Email has been used', 400

    if user['type'] != 'Admin' and user['role'] == 'Admin':
        return 'Invalid Role for current user type', 403

    user_collection.insert_one(user)
    #send_email(user['user_name'], user['email'])

    return 'Inserted a User!', 201

def edit_user_response(request: Request):
    '''
    :param request:
    find the user using ID provided in request,
    Update all the information inside the request to the specific ID 
    except password
    '''
    id = request.json.get('_id', '')
    if not ObjectId.is_valid(id):
        return 'Id is not valid', 400
    user = user_collection.find({'_id': ObjectId(id)})
    
    if user == {}:
        return 'Id is not in the database', 404

    update_list = request.json
    update_list.pop('_id')
    if 'password' in update_list:
        return 'You cannot reset password using edit user', 404

    
    for item in update_list:
        user_collection.update({'_id': ObjectId(id)}, {"$set": {item: update_list[item]}})
    return 'user updated', 202

def is_duplicate(key, value):
    '''
    :param key:
    :param value:
    check if any user's key is same as the new user's key value
    '''
    for info in user_collection.find({}, {key: 1}):
        print(info[key])
        if info[key] == value:
            return True
    return False