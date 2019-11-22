import os
import sys
import inspect
import bcrypt
import jwt
from datetime import datetime
from flask import jsonify
from flask import make_response
from bson.objectid import ObjectId

current_dir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir) 
from config import *
from response_authentication import *

def get_users_helper(db, ):
  print('hello')
  user_list = db[USERS_COLLECTION].find()
  resp = [{
    "id": str(user[MONGO_ID]),
    LOGIN: user[LOGIN],
    NAME: user[NAME]
  } for user in user_list
  ]
  return jsonify(resp)

def login_helper(db, request):
  auth = request.authorization
  if not auth or not auth.username or not auth.password:
    return make_response(NOT_VARIFIED, ERROR_CODE_401, LOGIN_REQUIRED)

  user = db[USERS_COLLECTION].find_one({LOGIN: auth.username})

  if not user:
    return make_response(NOT_VARIFIED, ERROR_CODE_401, LOGIN_REQUIRED)

  if bcrypt.checkpw(auth.password.encode(), user[PASSWORD].encode()):
    token = jwt.encode({SEED_1 : str(datetime.utcnow()), MONGO_ID: str(user[MONGO_ID]), SEED_2 : str(datetime.utcnow())}, SECRET_KEY_VALUE)
    db[USERS_COLLECTION].update_one({MONGO_ID: user[MONGO_ID]}, {"$set":{TOKEN: token.decode(UTF_8)}})
    return jsonify({TOKEN: token.decode(UTF_8)})

  return make_response(NOT_VARIFIED, ERROR_CODE_401, LOGIN_REQUIRED)

def logout_helper(db,request):
  user_object_id = request.json['user_id']
  if not user_object_id:
    return make_response(PARAM_UNAVAILABLE, ERROR_CODE_401, USER_REQUIRED)

  user_entry = db[USERS_COLLECTION].find_one({MONGO_ID: ObjectId(user_object_id)})

  if not user_entry:
    return make_response(PARAM_UNAVAILABLE, ERROR_CODE_401, USER_REQUIRED)
  
  query = {MONGO_ID: ObjectId(user_object_id)}
  changes = {"$set":{TOKEN: ""}}
  db[USERS_COLLECTION].update_one(query, changes)
  return make_response(SUCCESS_CODE)

def get_user_helper(db, user_id):
  if not user_id or user_id == "":
    return make_response(PARAM_UNAVAILABLE, ERROR_CODE_401, USER_REQUIRED)

  user_data = db[USERS_COLLECTION].find_one({MONGO_ID: ObjectId(user_id)})

  if not user_data:
    return make_response(PARAM_INVALID, ERROR_CODE_NOT_FOUND, USER_NOT_FOUND)

  resp = {
    USER_ID: str(user_data[MONGO_ID]),
    NAME: user_data[NAME],
    EMAIL: user_data[EMAIL],
    LOGIN: user_data[LOGIN]
  }
  return jsonify(resp)

def get_user_colors_helper(db, user_id):
  if not user_id or user_id == "":
    return make_response(PARAM_UNAVAILABLE, ERROR_CODE_401, USER_REQUIRED)

  colors_list = db[COLORS_COLLECTION].find({USER_ID: ObjectId(user_id)})
  
  if colors_list.count() <= 0:
        return make_response(COLORS_NOT_FOUND, ERROR_CODE_NOT_FOUND, USER_REQUIRED)

  resp = [{
    #COLOR_ID: str(color[MONGO_ID]),
    TAG: color[TAG],
    COLOR: color[COLOR]
  } for color in colors_list
  ]
  return jsonify(resp)