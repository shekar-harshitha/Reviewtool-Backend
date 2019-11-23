import jwt
from functools import wraps
from flask import Flask, jsonify, request, make_response
from pymongo import MongoClient
from bson.objectid import ObjectId

from helper_authentication import login_helper, logout_helper
from login_attributes_helper import *

import os,sys,inspect
current_dir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir) 
from config import *
from response_authentication import *

app = Flask(__name__)
client = MongoClient(MONGO_IP, MONGO_PORT)

db = client[MONGO_DB]


# token decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):

        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']
        else:
            return jsonify(INVALID_TOKEN), 401

        try:
            decoded_token = jwt.decode(token, SECRET_KEY_VALUE)
            if db[USERS_COLLECTION].find_one({MONGO_ID: ObjectId(decoded_token[MONGO_ID]), TOKEN: token}):
              return f(*args, **kwargs)
            else:
              return jsonify(INVALID_TOKEN), 401
        except Exception as e:
            return jsonify(INVALID_TOKEN), 401

    return decorated


@app.route('/login', methods=['POST'])
def login():
    return login_helper(db,request)


@app.route('/wfm/getUsers', methods=['GET'])
@token_required
def get_users():
    return get_users_helper(db)

@app.route('/logout', methods=['PATCH'])
def logout():
    return logout_helper(db,request)

@app.route('/wfm/getUser/<user_id>', methods=['GET'])
@token_required
def get_user(user_id):
    return get_user_helper(db, user_id)

@app.route('/wfm/getUserColors/<user_id>', methods=['GET'])
@token_required
def get_user_colors(user_id):
    return get_user_colors_helper(db, user_id)

@app.route('/wfm/getStages', methods=['GET'])
@token_required
def get_stages():
    return get_stages_helper(db)

@app.route('/wfm/getFrontendAttributes/<user_id>', methods=['GET'])
@token_required
def get_frontend_attributes(user_id):
    return get_frontend_attributes_helper(db, user_id)

if __name__ == "__main__":
    app.run(debug=True, host='127.0.0.1', port='27018')
