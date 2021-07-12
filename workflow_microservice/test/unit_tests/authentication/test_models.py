import unittest

from bson import ObjectId
from marshmallow import ValidationError

import test.constants as tc
from config import Config
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
from test.test_helper import (
    get_encrypted_password, check_password_hash, set_logger
)
from parameterized import parameterized
from unittest.mock import patch

from app.authentication.models import (
    login_user, get_user, get_user_v2, create_dict, response_user, get_users, update_user_password_email,
    update_user_password_id, add_user, change_status_user, update_user, is_valid_user_id
)
import constants as sut_const
import app.authentication.constants as mut_const
from manage import microservice_db as mongodb_client

#service fakes


@patch('app.authentication.models.microservice_db',mongodb_client)
class TestAuthenticationModels(unittest.TestCase):

    log = set_logger("Authentication Models Tests")
    users_collection = tc.COLLECTIONS['users']
    sut_config = Config()
    mock_data = None


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication models tests")
        cls.mock_data = setupMockData(mongodb_client)


    @parameterized.expand([
        #(mock_return, expected_return, changing_status),#
        (None, None, False),
        ({mut_const.STATUS:mut_const.DELETED}, None, False),
        ({mut_const.STATUS:mut_const.ACTIVE,mut_const.PASSWORD:get_encrypted_password('invalid_password')}, None, False),
        ({mut_const.STATUS:mut_const.INACTIVE,mut_const.PASSWORD:get_encrypted_password('password'), mut_const.EMAIL:"email"},
            {mut_const.STATUS:mut_const.INACTIVE,mut_const.PASSWORD:get_encrypted_password('password'), mut_const.EMAIL:"email"}, True),
        ({mut_const.STATUS:mut_const.ACTIVE,mut_const.PASSWORD:get_encrypted_password('password')},
            {mut_const.STATUS:mut_const.ACTIVE,mut_const.PASSWORD:get_encrypted_password('password')}, False),
    ])
    @patch('app.authentication.models.get_user')
    @patch('app.authentication.models.change_status_user')
    def test_login_user(self, mock_return, expected_return, changing_status, mock_changing_status_user, mock_get_user):
        mock_get_user.return_value = mock_return
        username = 'username'
        password = 'password'
        return_user = login_user(username,password)
        print('returned uers',return_user)
        mock_get_user.assert_called_with({mut_const.USERNAME:username})
        if changing_status:
            mock_changing_status_user.assert_called_with({mut_const.EMAIL:mock_return[mut_const.EMAIL]},mut_const.ACTIVE)
        else:
            mock_changing_status_user.assert_not_called()
        if expected_return is None:
            self.assertIsNone(return_user)
        else:
            self.assertEqual(expected_return,return_user)

    @parameterized.expand([
        ({'A':'a','B':'b'},['A','C'],{'A':'a','C':None})
    ])
    def test_create_dict(self, old_dict, new_list, expected_dict):
        result_dict = create_dict(old_dict,new_list)
        self.assertDictEqual(expected_dict,result_dict)


    def test_response_user_returns_desired_format(self):
        user = mongodb_client[tc.COLLECTIONS['users']].find_one({'username':self.mock_data.qa_admin_user['username']})
        user_resp = response_user(dict(user))
        self.assertEqual(user_resp[mut_const.FULL_NAME], user[mut_const.NAME])
        self.assertEqual(user_resp[mut_const.USER_ID], str(user[mut_const.MONGO_ID]))
        self.assertEqual(user_resp[mut_const.CREATION_TIME],
            user[mut_const.MONGO_ID].generation_time.strftime("%m/%d/%Y, %H:%M"))


    def test_can_get_user(self):
        user = mongodb_client[tc.COLLECTIONS['users']].find_one({'username': self.mock_data.qa_admin_user['username']})
        user_resp = get_user(user[mut_const.MONGO_ID])
        self.assertDictEqual(user,user_resp)


    def test_can_get_user_v2(self):
        user = mongodb_client[tc.COLLECTIONS['users']].find_one({'username': self.mock_data.qa_admin_user['username']})
        user_resp = get_user_v2(user[mut_const.MONGO_ID])
        self.assertDictEqual(user,user_resp)

    def test_can_get_user_v2_by_string(self):
        user = mongodb_client[tc.COLLECTIONS['users']].find_one({'username': self.mock_data.qa_admin_user['username']})
        user_resp = get_user_v2(str(user[mut_const.MONGO_ID]))
        self.assertDictEqual(user,user_resp)


    def test_get_users(self):
        expected_users = list(mongodb_client[tc.COLLECTIONS['users']]\
            .find({mut_const.STATUS: {mut_const.NE: mut_const.DELETED}}))
        actual_users = get_users()
        self.assertListEqual(expected_users,actual_users)


    def test_update_user_password_email(self):
        self.mock_data = resetMockData(mongodb_client)
        email = self.mock_data.qa_admin_user['email']
        password = "new_password"
        update_user_password_email(email,password)
        new_hashed_password = mongodb_client[sut_const.USERS_COLLECTION].find_one({'email':email})['password']
        self.assertTrue(check_password_hash(new_hashed_password,password))


    def test_update_user_password_id(self):
        id = self.mock_data.qa_admin_user['_id']
        password = "new_password2"
        update_user_password_id(id, password)
        new_hashed_password = mongodb_client[sut_const.USERS_COLLECTION].find_one({'_id': id})['password']
        self.assertTrue(check_password_hash(new_hashed_password, password))


    def test_add_user(self):
        # arrange
        user = {
            'role': 'Admin',
            'type': 'Admin',
            'email': 'tester3@gmail.com',
            'password': 'pass1234',
            'username': 'TESTER3'
        }
        # act
        resp = add_user(user)
        # assert
        added_user = mongodb_client[sut_const.USERS_COLLECTION].find_one({'_id': resp['_id']})
        for key, val in user.items():
            if key == 'password':
                self.assertTrue(check_password_hash(added_user[key], val))
            else:
                self.assertEqual(val, added_user[key])


    def test_change_status_user(self):
        # arrange
        user_id = self.mock_data.qa_coder_user['_id']
        key_arg = {'_id': user_id}
        state = 'Overactive'
        # act
        change_status_user(key_arg, state)
        # assert
        updated_user = mongodb_client[sut_const.USERS_COLLECTION].find_one({'_id': user_id})
        self.assertEqual(state, updated_user['status'])


    def test_update_user(self):
        # arrange
        user_id = self.mock_data.qa_admin_user['_id']
        update = {
            'email': 'new_fake_email@gmail.com',
            'type': 'Reviewer',
            'role': 'OCR Specialist',
            'audit_frequency': '50%'
        }
        # act
        update_user(user_id, update)
        # assert
        updated_user = mongodb_client[sut_const.USERS_COLLECTION].find_one({'_id': user_id})
        for key, val in update.items():
            self.assertEqual(val, updated_user[key])


    def test_is_valid_user_id(self):
        # arrange
        subtests = [
            {'user_id': 'random_string', 'raise_ex': False, 'return_val': None, 'throw': True},
            {'user_id': ObjectId(), 'raise_ex': False, 'return_val': False, 'throw': False},
            {'user_id': ObjectId(), 'raise_ex': True, 'return_val': None, 'throw': True},
            {'user_id': self.mock_data.qa_admin_user['_id'], 'raise_ex': False, 'return_val': True, 'throw': False},
        ]
        for subtest in subtests:
            with self.subTest(**subtest):
                user_id = subtest['user_id']
                raise_ex = subtest['raise_ex']
                return_val = subtest['return_val']
                throw = subtest['throw']
                if throw:
                    with self.assertRaises(ValidationError):
                        is_valid_user_id(user_id, raise_ex)
                else:
                    # act
                    res = is_valid_user_id(user_id, raise_ex)
                    # assert
                    self.assertEqual(res, return_val)


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()