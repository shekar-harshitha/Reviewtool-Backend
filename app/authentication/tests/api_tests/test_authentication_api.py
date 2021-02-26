import unittest
from logger import BaseLogger
import requests
from requests.auth import HTTPBasicAuth
import tests.constants as test_const
from config import Config
import constants as app_const
import authentication.constants as auth_const
import time
import jwt
from parameterized import parameterized
from tests.test_data import (
    qa_admin_user,
    qa_coder_user,
    sample_test_users)
from datetime import datetime
from tests.test_helper import (
    get_mongodb_client,
    get_auth,
    create_auth,
    check_password_hash,
    request_cmd,
    parameterized_test_name
)


class TestAuthenticationApi(unittest.TestCase):

    log = BaseLogger("Authentication API Tests")
    users_collection = test_const.COLLECTIONS['users']
    qa_admin = qa_admin_user
    qa_coder = qa_coder_user
    sut_config = Config()
    admin_auth = get_auth(qa_admin['username'],qa_admin['password'])
    coder_auth = get_auth(qa_coder['username'],qa_coder['password'])
    mongodb_client = get_mongodb_client()
    qa_admin_snapshot = None
    qa_coder_snapshot = None


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication api tests")
        cls.qa_admin_snapshot = cls.mongodb_client[cls.users_collection].find_one({'username':cls.qa_admin['username']})
        cls.qa_coder_snapshot = cls.mongodb_client[cls.users_collection].find_one({'username':cls.qa_coder['username']})


    def test_login_happy(self):
        basic_auth = HTTPBasicAuth(self.qa_admin["username"], self.qa_admin["password"])
        resp = requests.post(url=test_const.HOST_SERVER+test_const.AUTH_PATHS['login'],auth=basic_auth)
        # assert we recieved a OK response
        self.assertEqual(resp.status_code,200)
        json_resp = resp.json()
        # check user attributes
        self.assertEqual(json_resp.get('username'),self.qa_admin.get('username'))
        self.assertEqual(json_resp.get('email'),self.qa_admin.get('email'))
        self.assertEqual(json_resp.get('account_created'),self.qa_admin.get('account_created'))
        self.assertEqual(json_resp.get('full_name'),self.qa_admin.get('full_name'))
        self.assertEqual(json_resp.get('role'),self.qa_admin.get('role'))
        self.assertEqual(json_resp.get('status'),self.qa_admin.get('status'))
        # check that token_expiration is equal to config
        self.assertEqual(json_resp.get('token_expiration'),Config.TOKEN_EXPIRE_DELTA*60)


    def test_jwt_token(self):
        basic_auth = HTTPBasicAuth(self.qa_admin["username"], self.qa_admin["password"])
        resp = requests.post(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['login'],auth=basic_auth)
        # decode JWT token using secret key and HS256 algorithm
        decoded_jwt = jwt.decode(resp.json().get('token'), key=self.sut_config.SECRET_KEY, algorithms=['HS256'])
        self.log.info("Sample user token:\n"+str(decoded_jwt))
        # tests that user_claims type and role equal that of user
        user_claims = decoded_jwt.get('user_claims')
        self.assertEqual(user_claims.get('role'),self.qa_admin.get('role'))
        self.assertEqual(user_claims.get('type'),self.qa_admin.get('type'))
        # tests that expires in configured seconds (within 10 seconds of)
        expires_in_seconds = (datetime.fromtimestamp(decoded_jwt.get('exp')) - datetime.now()).total_seconds()
        config_expires_in_seconds = Config.TOKEN_EXPIRE_DELTA*60
        self.assertAlmostEqual(expires_in_seconds,config_expires_in_seconds,delta=10)


    @unittest.skip("endpoint failing")
    def test_forgot_password_happy(self):
        resp = requests.post(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['forgot_password'],
            data={"email":self.qa_admin.get('email'),"password":self.qa_admin.get('password')})
        # seems to fail on: ssl.SSLError: [SSL: WRONG_VERSION_NUMBER] wrong version number (_ssl.c:1125)
        # need to update ENV vars for email connection (connect with Victor)
        self.assertEqual(resp.status_code,200)
        json_resp = resp.json()
        # TODO: check email for email verification with new password


    def test_can_create_valid_token(self):
        auth = create_auth(self.qa_admin['username'], test_const.ADMIN_CLAIMS, 60)
        resp = requests.get(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['get_users'], headers=auth)
        self.assertEqual(resp.status_code, 200)


    @parameterized.expand(test_const.SECURE_ENDPOINTS)
    def test_cannot_get_endpoint_without_valid_token(self, path, method):
        self.log.info(f"Testing with path: {path} and method: {method}")
        resp = request_cmd(method=method,url=test_const.HOST_SERVER + path)
        self.assertEqual(resp.status_code, 401)


    def test_cannot_get_users_with_expired_token(self):
        # setting token only valid for 1 second but then using it after 2 seconds
        auth = create_auth(self.qa_admin['username'],test_const.ADMIN_CLAIMS,1)
        time.sleep(2)
        resp = requests.get(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['get_users'],headers=auth)
        self.assertEqual(resp.status_code, 401)


    def test_cannot_get_users_as_non_admin(self):
        resp = requests.get(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['get_users'],headers=self.coder_auth)
        self.assertEqual(resp.status_code, 403)


    def test_get_users_happy(self):
        # tests number of users matches and usertype
        resp = requests.get(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['get_users'],headers=self.admin_auth)
        self.assertEqual(resp.status_code,200)
        api_users = resp.json().get("users")
        # get users straight from db where status not equal to Deleted (i.e., active users)
        db_users = self.mongodb_client[app_const.USERS_COLLECTION].\
            find({auth_const.STATUS: {auth_const.NE: auth_const.DELETED}})
        db_users = list(dict(user) for user in db_users)
        self.assertEqual(len(api_users),len(db_users))


    def test_get_user_happy(self):
        path = test_const.AUTH_PATHS['get_user'].replace('<user_id>',self.qa_coder['user_id'])
        resp = requests.get(url=test_const.HOST_SERVER + path,headers=self.admin_auth)
        user = resp.json()
        self.assertEqual(user['account_created'],self.qa_coder['account_created'])
        self.assertEqual(user['email'],self.qa_coder['email'])
        self.assertEqual(user['role'],self.qa_coder['role'])
        self.assertEqual(user['status'],self.qa_coder['status'])
        self.assertEqual(user['type'],self.qa_coder['type'])
        self.assertEqual(user['username'],self.qa_coder['username'])


    @unittest.skip("failing on email functionality")
    def test_add_user_happy(self):
        test_user = sample_test_users['test_coder']
        resp = requests.post(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['add_user'],
            json=test_user,headers=self.admin_auth)
        # verify user in DB
        user = self.mongodb_client[self.users_collection].find_one({"username": test_user['username']})
        self.assertEqual(user['username'],test_user['username'])
        # remove added tests user
        self.mongodb_client[self.users_collection].delete_one({"username": test_user['username']})
        # seems to fail on sending email: ssl.SSLError: [SSL: WRONG_VERSION_NUMBER] wrong version number (_ssl.c:1125)
        # TODO: tests confirmation email
        self.assertEqual(200,resp.status_code)


    def test_user_cannot_be_added_with_faulty_args(self):
        test_coder = sample_test_users['test_coder']
        del test_coder['role']
        resp = requests.post(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['add_user'],
            json=test_coder, headers=self.admin_auth)
        self.assertEqual(400,resp.status_code)


    def test_add_duplicate_user_fails(self):
        sample_user = sample_test_users['test_coder']
        self.mongodb_client[self.users_collection].insert_one(sample_user)
        del sample_user['_id']
        resp = requests.post(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['add_user'],
            json=sample_user,headers=self.admin_auth)
        self.log.info("Removing added tests user/s")
        self.mongodb_client[self.users_collection].delete_many({"username": sample_user['username']})
        self.assertEqual(409,resp.status_code)


    def test_able_to_remove_user_happy(self):
        # first insert new user to be removed
        sample_user = sample_test_users['test_coder']
        inserted_id = self.mongodb_client[self.users_collection].insert_one(sample_user).inserted_id
        # 'delete' user
        remove_user_path = test_const.AUTH_PATHS['remove_user'].replace('<user_id>',str(inserted_id))
        resp = requests.put(url=test_const.HOST_SERVER + remove_user_path,headers=self.admin_auth)
        self.assertEqual(200,resp.status_code)
        # assert that removed user is still present in mongodb but has status equal to 'Deleted'
        sample_user_status = self.mongodb_client[self.users_collection].find_one({'_id':inserted_id})['status']
        self.assertEqual('Deleted',sample_user_status)
        # cleanup: remove mock sample user
        self.mongodb_client[self.users_collection].delete_one({'_id':inserted_id})


    def test_able_to_edit_user_happy(self):
        # first insert new user to be removed
        sample_coder = sample_test_users['test_coder']
        inserted_id = self.mongodb_client[self.users_collection].insert_one(sample_coder).inserted_id
        edit_user_path = test_const.AUTH_PATHS['edit_user'].replace('<user_id>',str(inserted_id))
        # perform update to admin
        update = {'type':'Admin','role':'Admin'}
        resp = requests.put(url=test_const.HOST_SERVER + edit_user_path,json=update,headers=self.admin_auth)
        self.assertEqual(200,resp.status_code)
        sample_user_updated = self.mongodb_client[self.users_collection].find_one({'_id':inserted_id})
        # remove mock sample user
        self.mongodb_client[self.users_collection].delete_one({'_id': inserted_id})
        # perform assertion
        self.assertEqual('Admin',sample_user_updated['type'])
        self.assertEqual('Admin',sample_user_updated['role'])


    def test_password_change_happy(self):
        # note change password is based on the user with the identity of the authorization token
        new_password = "new password"
        user = self.qa_admin
        resp = requests.put(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['change_password'],
            json={"password":new_password},headers=self.admin_auth)
        self.assertEqual(resp.status_code,202)
        # get updated password from mongodb
        new_password_hashed = self.mongodb_client[self.users_collection].find_one({'username':user['username']})['password']
        # restore original password
        original_hashed_password = user['password_hashed']
        self.mongodb_client[self.users_collection].update_one({'username':user['username']}, {"$set": {"password": original_hashed_password}})
        # perform assertion
        self.assertTrue(check_password_hash(new_password_hashed,new_password))


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication api tests")
        # delete any tests users created as part of testing
        cls.mongodb_client[cls.users_collection].delete_many({'username':sample_test_users['test_coder']['username']})
        # restore qa user attributes in case they changed during tests
        qa_admin_update = cls.qa_admin_snapshot.copy()
        del qa_admin_update['_id']
        cls.mongodb_client[cls.users_collection].update({'_id':cls.qa_admin_snapshot}, qa_admin_update)
        qa_coder_update = cls.qa_coder_snapshot.copy()
        del qa_coder_update['_id']
        cls.mongodb_client[cls.users_collection].update({'_id':cls.qa_coder_snapshot}, qa_coder_update)



if __name__ == '__main__':
    unittest.main()