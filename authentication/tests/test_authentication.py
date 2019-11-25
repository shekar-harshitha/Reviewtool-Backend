import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

import json
import jwt
from bson import ObjectId
from flask_api import status
from flask_testing import TestCase
from requests.auth import _basic_auth_str

from constants import *
from manage import app, mongo, bcrypt
from authentication.views import get_token
import constants as const


class TestUserAuthentication(TestCase):

    """ Base Tests """

    def create_app(self):
        app.config.from_object('authentication.config.TestingConfig')
        return app

    def setUp(self) -> None:
        self.app = self.create_app()
        self.creation_time = datetime.now()
        self.db = mongo[app.config[MONGO_DB]]
        self.user_id = self.db[USERS_COLLECTION].insert_one(
            {
              LOGIN: TEST_LOGIN_USER,
            }
        ).inserted_id

    def test_user_encoded_token(self):
        token = get_token(self.user_id, self.creation_time, self.creation_time + timedelta(days=365))
        decoded_token = jwt.decode(token, app.config.get(const.SECRET_KEY))
        self.assertGreater(
            datetime.strptime(decoded_token['expiry_time'], "%m-%d-%Y %HH:%MM"), self.creation_time,
            "Expiry time should be greater than creation time."
        )
        self.assertEqual(
            self.db[const.USERS_COLLECTION].find({MONGO_ID: ObjectId(decoded_token[MONGO_ID])}).count(), 1,
            "Only one user should be present against this ID"
        )

    def test_user_expired_token(self):
        token = get_token(self.user_id, self.creation_time, self.creation_time - timedelta(days=365))
        decoded_token = jwt.decode(token, app.config.get(const.SECRET_KEY))
        self.assertLess(
            datetime.strptime(decoded_token['expiry_time'], "%m-%d-%Y %HH:%MM"), self.creation_time,
            "Expiry time should be greater than creation time."
        )

    def tearDown(self) -> None:
        mongo.drop_database(self.app.config[MONGO_DB])


class TestAuthenticationAPICalls(unittest.TestCase):
    """ Base Tests """
    def create_app(self):
        app.config.from_object('authentication.config.TestingConfig')
        return app

    def setUp(self) -> None:
        patch('decorators.token_required').start()
        self.app = self.create_app()
        self.db = mongo[app.config[MONGO_DB]]
        self.client = self.app.test_client()
        self.creation_time = datetime.now()
        self.user_id = self.db[USERS_COLLECTION].insert_one(
            {
                LOGIN: TEST_LOGIN_USER,
                PASSWORD: bcrypt.generate_password_hash(TEST_LOGIN_USER_PASSWORD).decode(UTF_8)
            }
        ).inserted_id
        self.token = get_token(self.user_id, self.creation_time, self.creation_time + timedelta(days=365))

    @patch('views.login_helper')
    def test_login_api(self, mock_authenticate):
        response = self.client.post("/login",  headers={'Authorization': _basic_auth_str(TEST_LOGIN_USER, TEST_LOGIN_USER_PASSWORD)})
        assert response.status_code == status.HTTP_200_OK
        data = json.loads(response.data)
        self.assertTrue('token' in data.keys(), "Token not present in response dict.")

    @patch('views.get_users_helper')
    def test_get_users(self, mock_authenticate):
        response = self.client.get("/getUsers",  headers={'Authorization': f'Bearer {self.token}'})
        assert response.status_code == status.HTTP_200_OK
        data = json.loads(response.data)
        self.assertTrue('users' in data.keys(), "Users List not present in response dict.")
        self.assertEqual(len(data['users']), 1, "Only one user should be present in database")

    def tearDown(self) -> None:
        mongo.drop_database(self.app.config[MONGO_DB])


if __name__ == '__main__':
    unittest.main()
