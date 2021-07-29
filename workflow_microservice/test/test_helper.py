import re
from datetime import timedelta
from bson import ObjectId
from flask_jwt_extended import create_access_token
from pymongo import MongoClient
import requests
import test.constants as test_const
from requests.auth import HTTPBasicAuth
import app.authentication.constants as auth_const
import jwt
from config import Config
from app.label.service import Label, generate_label
sut_config = Config()
from functools import lru_cache
import random
import string


def get_mongodb_client():
    mongodb_connection_string = f'mongodb://{sut_config.MONGO_USER}:{sut_config.MONGO_PASSWORD}@{sut_config.MONGO_IP}:{sut_config.MONGO_PORT}/'
    mongo_client = MongoClient(mongodb_connection_string)
    mongodb_client = mongo_client[sut_config.MICROSERVICE_DB]
    return mongodb_client


def set_logger(title):
    from logger import BaseLogger
    return BaseLogger(title)


@lru_cache
def get_encrypted_password(password):
    from manage import bcrypt
    return bcrypt.generate_password_hash(password).decode(auth_const.UTF_8)


def check_password_hash(hashed_password, password):
    from manage import bcrypt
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


def return_mock_args(*args):
    """
    Test helper method used with mock object side_effect to
    return the args passed to the mocked object
    """
    if len(args) == 0:
        return None
    elif len(args) == 1:
        return args[0]
    else:
        return args


def random_data_gen(data_type, **kwargs):
    """
    Tests helper method which allows us to pass a datatype and
    will return a random arbitrary value of that datatype which will be used for testing
    """
    if data_type == int:
        return random.randint(1,100)
    elif data_type == float:
        return random.random()
    elif data_type == str:
        length = 10
        return ''.join(random.choice(string.ascii_uppercase) for _ in range(length))
    elif data_type == list:
        length = 10
        return [random.randint(1,10) for i in range(length)]
    elif data_type == dict:
        length = 10
        return {random.choice(string.ascii_uppercase):random.choice(string.ascii_lowercase) for _ in range(length)}
    elif data_type == Label:
        return generate_label(
            label_id=str(ObjectId()),
            locations=[],
            deleted=False if random.randint(1,2) == 1 else True,
            is_valid='yes' if random.randint(1,2) == 1 else 'no'
        )


def camel_to_snake(name: str) -> str:
    name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()


def snake_to_camel(name: str) -> str:
    titleCaseVersion = name.title().replace("_", "")
    camelCaseVersion = titleCaseVersion[0].lower() + titleCaseVersion[1:]
    return camelCaseVersion


def camel_to_snake_obj(d: dict) -> dict:
    d2 = {}
    for k, v in d.items():
        k_new = camel_to_snake(k)
        d2[k_new] = v
    return d2


def snake_to_camel_obj(d: dict) -> dict:
    d2 = {}
    for k, v in d.items():
        k_new = snake_to_camel(k)
        d2[k_new] = v
    return d2

