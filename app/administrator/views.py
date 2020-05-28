from flask import jsonify, Request
from manage import user_collection
from bson.objectid import ObjectId
from authentication.views import send_email
import re
import json
import administrator.constants as const

regex = '^[a-z0-9]+[\._]?[a-z0-9]+[@]\w+[.]\w{2,3}$'

def get_users_id():
    '''
    This function will return all the users' id in the user collection in a list
    
    '''
    user_id = []
    for user in user_collection.find({}):
        id = user.pop(const.ID)
        user_id.append(str(id))
    return user_id

def get_users_response():
    '''
    This function will return all the users' info in user collection in a json file
    except password
    '''
    user_list = []
    for user in user_collection.find({}):
        id = user.pop(const.ID)
        if const.PASSWORD in user:
            user.pop(const.PASSWORD)
        user[const.ID] = str(id)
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

    user = user_collection.find_one({const.ID: ObjectId(id)})
    id = user.pop(const.ID)
    user.pop(const.PASSWORD)
    user[const.ID] = str(id)
    return jsonify(user), 200

def remove_user_response(id):
    '''
    :param id:
    find the user with specific id and remove it from the user collection
    '''
    user_id_list = get_users_id()
    if str(id) in user_id_list:
        user_collection.delete_many({const.ID: ObjectId(id)})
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
    user[const.FULLNAME] = str(request.json.get(const.FULLNAME, ''))
    user[const.FIRSTNAME] = str(request.json.get(const.FIRSTNAME, ''))
    user[const.LASTNAME] = str(request.json.get(const.LASTNAME, ''))
    user[const.USERNAME] = str(request.json.get(const.USERNAME, ''))
    user[const.EMAIL] = str(request.json.get(const.EMAIL, ''))
    user[const.CREATED] = str(request.json.get(const.CREATED, ''))
    user[const.ROLE] = str(request.json.get(const.ROLE, ''))
    user[const.TYPE] = str(request.json.get(const.TYPE, ''))
    #user[const.PASSWORD] = str(request.json.get(const.PASSWORD, ''))
    user[const.CHART] = [] if user[const.ROLE] == 'Reviewer' else None
    
    if user[const.USERNAME] == '':
        return 'You need a username', 401

    if is_duplicate(const.USERNAME, user[const.USERNAME]):
        return 'Username has been used', 400
    
    if not re.search(regex, user[const.EMAIL]):
        return 'Invalid Email', 401

    if is_duplicate(const.EMAIL, user[const.EMAIL]):
        return 'Email has been used', 400
        
    if user[const.TYPE] not in const.TYPE_LIST:
        return 'Invalid Type for current user, user type has to be one of these: Admin, Reviewer', 403

    if user[const.ROLE] not in const.ROLE_LIST:
        return 'Invalid Role for current user, user type has to be one of these: Admin, OCR Specialist, OCR Auditor, RA Coder, RA Auditor', 403
    
    if user[const.TYPE] != 'Admin' and user[const.ROLE] == 'Admin':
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
    id = request.json.get(const.ID, '')
    if not ObjectId.is_valid(id):
        return 'Id is not valid', 400
    user = user_collection.find({const.ID: ObjectId(id)})
    
    if user == {}:
        return 'Id is not in the database', 404

    update_list = request.json
    update_list.pop(const.ID)
    if const.PASSWORD in update_list:
        return 'You cannot reset password using edit user', 404

    
    for item in update_list:
        if item not in const.EDIT_WHITE_LIST:
            return 'You cannot update ' + str(item) + ' in edit user API', 404
        user_collection.update({const.ID: ObjectId(id)}, {"$set": {item: update_list[item]}})
    return 'User updated', 202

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