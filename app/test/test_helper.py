from datetime import timedelta
from flask_jwt_extended import create_access_token
from pymongo import MongoClient
import requests
import test.constants as test_const
from requests.auth import HTTPBasicAuth
from manage import bcrypt
import authentication.constants as auth_const
import jwt
from config import Config
sut_config = Config()
import os, sys


def get_mongodb_client():
    mongo_client = MongoClient(sut_config.MONGO_IP, sut_config.MONGO_PORT)
    mongodb_client = mongo_client[sut_config.MICROSERVICE_DB]
    return mongodb_client


def get_encrypted_password(password):
    return bcrypt.generate_password_hash(password).decode(auth_const.UTF_8)


def check_password_hash(hashed_password, password):
    return bcrypt.check_password_hash(hashed_password, password)


def get_jwt_token(username,password):
    resp = requests.post(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['login'],auth=HTTPBasicAuth(username, password))
    # decode JWT token using secret key and HS256 algorithm
    jwt_token = resp.json().get('token')
    return jwt_token


def get_auth(username, password):
    jwt_token = get_jwt_token(username,password)
    auth = {'Authorization': 'Bearer {}'.format(jwt_token)}
    return auth


def create_jwt(payload, secret, algorithm="HS256"):
    return  jwt.encode(payload, secret, algorithm=algorithm)


def create_auth(username, claims, token_expire_delta):
    mongodb_client = get_mongodb_client()
    user = mongodb_client['users'].find_one({"username": username})
    token = create_access_token(
        identity=str(user["_id"]),
        user_claims=claims,
        expires_delta=timedelta(seconds=token_expire_delta),
    )
    auth = {'Authorization': 'Bearer {}'.format(token)}
    return auth


def request_cmd(method, **kwargs):
    if method.lower() == 'get':
        return requests.get(**kwargs)
    elif method.lower() == 'post':
        return requests.post(**kwargs)
    elif method.lower() == 'put':
        return requests.put(**kwargs)
    elif method.lower() == 'delete':
        return requests.delete(**kwargs)
    else:
        return None
