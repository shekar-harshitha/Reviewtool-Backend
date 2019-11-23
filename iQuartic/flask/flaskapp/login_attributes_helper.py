from flask import json
from flask import make_response
from bson.objectid import ObjectId
from config import *
from response_authentication import *

def get_users_helper(db):
  user_list = db[USERS_COLLECTION].find()
  resp = [{
    USER_ID: str(user[MONGO_ID]),
    LOGIN: user[LOGIN],
    NAME: user[NAME]
  } for user in user_list
  ]
  return json.dumps(resp)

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
  return json.dumps(resp)

def get_user_colors_helper(db, user_id):
  if not user_id or user_id == "":
    return make_response(PARAM_UNAVAILABLE, ERROR_CODE_401, USER_REQUIRED)

  colors_list = db[COLORS_COLLECTION].find({USER_ID: ObjectId(user_id)})
  
#   if colors_list.count() <= 0:
#         return make_response(COLORS_NOT_FOUND, ERROR_CODE_NOT_FOUND, USER_REQUIRED)

  resp = [{
    #COLOR_ID: str(color[MONGO_ID]),
    TAG: color[TAG],
    COLOR: color[COLOR]
  } for color in colors_list
  ]
  return json.dumps(resp)

def get_stages_helper(db):
  stages_list = db[STAGES_COLLECTION].find()

  if stages_list.count() <= 0:
        return make_response(STAGES_NOT_FOUND, ERROR_CODE_NOT_FOUND)

  stages = []
  for stage in stages_list:
        stages.append(stage[STAGE])
  resp = [{STAGES: stages}]
  return json.dumps(resp)

def get_frontend_attributes_helper(db, user_id):
  if not user_id or user_id == "":
    return make_response(PARAM_UNAVAILABLE, ERROR_CODE_401, USER_REQUIRED)
  
  user_data = db[USERS_COLLECTION].find_one({MONGO_ID: ObjectId(user_id)})
  if not user_data:
    return make_response(PARAM_INVALID, ERROR_CODE_NOT_FOUND, USER_NOT_FOUND)

  users = json.loads(get_users_helper(db))
  stages = json.loads(get_stages_helper(db))[0][STAGES]
  colors = json.loads(get_user_colors_helper(db, user_id))
  configs = []

  resp = {USERS: users, STAGES: stages, COLORS: colors, CONFIGURATIONS: configs}
  return json.dumps(resp)