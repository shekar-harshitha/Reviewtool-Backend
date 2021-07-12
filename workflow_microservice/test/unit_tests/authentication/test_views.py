import unittest
from unittest.mock import patch, MagicMock

import mongomock
from bson import ObjectId

import constants as sut_const
from app.authentication import constants as mut_const
from app.authentication.views import login_response, refresh_user_token, generate_secure_password, is_valid, \
    forgot_password_response, change_password_response, get_users_response, get_user_response, add_user_response, \
    delete_user_response, update_user_response
from config import Config
from test.test_helper import set_logger, random_data_gen
import test.constants as tc
from test.setup_mock_data import (
    setupMockData, tearDownMockData
)
from manage import microservice_db as mongodb_client


class TestAuthenticationViews(unittest.TestCase):

    log = set_logger("Authentication Views Tests")
    users_collection = tc.COLLECTIONS['users']
    sut_config = Config()
    mock_data = None

    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication models tests")
        cls.mock_data = setupMockData(mongodb_client)


    @patch('app.authentication.views.login_user')
    def test_login_response(self, mock_login_user):
        # arrange
        mock_user = mongodb_client[self.users_collection].find_one(
            {'_id': self.mock_data.qa_admin_user['_id']}
        )
        mock_login_user.return_value = mock_user
        # act
        resp = login_response('anything', 'anything')
        # assert
        self.assertEqual(200, resp[0].status_code)
        self.assertIsNotNone(resp[0].json['token'])
        self.assertIsNotNone(resp[0].json['refresh_token'])
        self.assertEqual(str(mock_user['_id']), resp[0].json['user_id'])

    @patch('app.authentication.views.login_user')
    def test_login_response_failed(self, mock_login_user):
        # arrange
        mock_user = None
        mock_login_user.return_value = mock_user
        # act
        resp = login_response('anything', 'anything')
        # assert
        self.assertEqual(401, resp[1])

    @patch('app.authentication.views.get_user_v2')
    def test_refresh_user_token(self, mock_get_user_v2):
        # arrange
        mock_user = mongodb_client[self.users_collection].find_one(
            {'_id': self.mock_data.qa_admin_user['_id']}
        )
        mock_get_user_v2.return_value = mock_user
        # act
        resp = refresh_user_token('anything')
        # assert
        self.assertEqual(200, resp[0].status_code)
        self.assertIsNotNone(resp[0].json['token'])
        self.assertEqual(str(mock_user['_id']), resp[0].json['user_id'])

    def test_generate_secure_password(self):
        # arrange
        # act
        secure_password = generate_secure_password(10)
        # assert
        self.assertEqual(10, len(secure_password))
        self.assertTrue(is_valid(secure_password, mut_const.SPECIAL_CHAR))

    @patch('app.authentication.views.send_email')
    @patch('app.authentication.views.update_user_password_email')
    @patch('app.authentication.views.change_status_user')
    @patch('app.authentication.views.generate_secure_password')
    @patch('app.authentication.views.get_user')
    def test_forgot_password_response(
            self,
            mock_get_user,
            mock_generate_secure_password,
            mock_change_status_user,
            mock_update_user_password_email,
            mock_send_email
    ):
        # arrange:
        mock_email = 'any_email'
        mock_password = 'insecure'
        mock_user = mongodb_client[self.users_collection].find_one(
            {'_id': self.mock_data.qa_admin_user['_id']}
        )
        mock_get_user.return_value = mock_user
        mock_generate_secure_password.return_value = mock_password
        # act
        resp = forgot_password_response(mock_email)
        # assert
        # m = MagicMock()
        # m.assert_called_once_with()
        mock_update_user_password_email.assert_called_once_with(mock_email, mock_password)
        mock_change_status_user.assert_called_once_with({mut_const.EMAIL: mock_email}, mut_const.INACTIVE)
        mock_send_email.assert_called_once_with(mock_user['username'], mock_email, mock_password)
        self.assertEqual(200, resp.status_code)

    @patch('app.authentication.views.get_user')
    def test_forgot_password_response_user_not_found(self, mock_get_user):
        # arrange:
        mock_email = 'any_email'
        mock_get_user.return_value = None
        # act
        resp = forgot_password_response(mock_email)
        # assert
        self.assertEqual(404, resp.status_code)

    @patch('app.authentication.views.get_user')
    def test_forgot_password_response_user_deleted(self, mock_get_user):
        # arrange:
        mock_email = 'any_email'
        mock_user = mongodb_client[self.users_collection].find_one(
            {'_id': self.mock_data.qa_admin_user['_id']}
        )
        mock_user[mut_const.STATUS] = mut_const.DELETED
        mock_get_user.return_value = mock_user
        # act
        resp = forgot_password_response(mock_email)
        # assert
        self.assertEqual(403, resp.status_code)

    @patch('app.authentication.views.update_user_password_id')
    def test_change_password_response(self, mock_update_user_password_id):
        # arrange
        mock_user_id = str(ObjectId())
        mock_password = 'test_pwd'
        # act
        resp = change_password_response(mock_user_id, mock_password)
        # assert
        mock_update_user_password_id.assert_called_once_with(ObjectId(mock_user_id), mock_password)
        self.assertEqual(202, resp.status_code)

    @patch('app.authentication.views.get_users')
    def test_get_users_response(self, mock_get_users):
        # arrange
        mock_users = list(mongodb_client[self.users_collection].find())
        mock_get_users.return_value = mock_users
        # act
        resp = get_users_response()
        # assert
        self.assertEqual(200, resp.status_code)
        users_resp = resp.json['users']
        self.assertEqual(len(mock_users), len(users_resp))
        self.assertListEqual(
            sorted([
                mut_const.EMAIL,
                mut_const.USER_TYPE,
                mut_const.USER_ROLE,
                mut_const.USERNAME,
                mut_const.AUDIT_FREQUENCY,
                mut_const.STATUS,
                mut_const.FULL_NAME,
                mut_const.USER_ID,
                mut_const.CREATION_TIME
            ]),
            sorted(list(users_resp[0].keys()))
        )

    @patch('app.authentication.views.get_user')
    def test_get_user_response(self, mock_get_user):
        # arrange
        mock_user = mongodb_client[self.users_collection].find_one({'_id': self.mock_data.qa_admin_user['_id']})
        mock_get_user.return_value = mock_user
        # act
        resp = get_user_response(ObjectId())
        # assert
        self.assertEqual(200, resp.status_code)
        user_resp = resp.json
        self.assertListEqual(
            sorted([
                mut_const.EMAIL,
                mut_const.USER_TYPE,
                mut_const.USER_ROLE,
                mut_const.USERNAME,
                mut_const.AUDIT_FREQUENCY,
                mut_const.STATUS,
                mut_const.FULL_NAME,
                mut_const.USER_ID,
                mut_const.CREATION_TIME
            ]),
            sorted(list(user_resp.keys()))
        )
        self.assertEqual(user_resp[mut_const.USER_ID], str(mock_user['_id']))

    @patch('app.authentication.views.send_email')
    def test_add_user_response(self, mock_send_email):
        # arrange:
        existing_username = self.mock_data.qa_admin_user['username']
        subtests = [
            {
                'new_user':{
                    'full_name': random_data_gen(str),
                    'username': random_data_gen(str),
                    'email': random_data_gen(str),
                    'type': 'Admin',
                    'role': 'Admin',
                    'audit_frequency': '100%',
                },
                'response_code': 200
            },
            {
                'new_user':{
                    'full_name': random_data_gen(str),
                    'username': random_data_gen(str),
                    'email': random_data_gen(str),
                    'type': 'Admin',
                    'audit_frequency': '100%',
                },
                'response_code': 400
            },
            # TODO: need to fix SUT
            # {
            #     'new_user':{
            #         'full_name': random_data_gen(str),
            #         'username': existing_username,
            #         'email': random_data_gen(str),
            #         'type': 'Admin',
            #         'role': 'Admin',
            #         'audit_frequency': '100%',
            #     },
            #     'response_code': 409
            # }
        ]
        for subtest in subtests:
            with self.subTest(**subtest):
                new_user = subtest['new_user']
                response_code = subtest['response_code']
                # act
                resp = add_user_response(new_user)
                # assert
                self.assertEqual(response_code, resp.status_code)

    @patch('app.authentication.views.change_status_user')
    def test_delete_user_response(self, mock_change_status_user):
        # arrange:
        mock_user_id = str(ObjectId())
        # act:
        resp = delete_user_response(mock_user_id)
        # assert:
        mock_change_status_user.assert_called_once_with({'_id': ObjectId(mock_user_id)}, mut_const.DELETED)
        self.assertEqual(resp.status_code, 200)

    @patch('app.authentication.views.update_user')
    def test_update_user_response(self, mock_update_user):
        # arrange:
        mock_user_id = str(ObjectId())
        update = {'role': 'IDK'}
        # act:
        resp = update_user_response(mock_user_id, update)
        # assert:
        mock_update_user.assert_called_once_with(mock_user_id, update)
        self.assertEqual(resp.status_code, 200)

    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()