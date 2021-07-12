import unittest
import requests
from requests.auth import HTTPBasicAuth
import test.constants as tc
from config import Config
import constants as app_const
import app.authentication.constants as auth_const
import time
import jwt
from parameterized import parameterized
from test.test_data import (
    sample_test_users,
    secure_enpoints,
)
from datetime import datetime
from test.test_helper import (
    get_mongodb_client,
    get_auth,
    create_auth,
    check_password_hash,
    request_cmd,
    get_encrypted_password, set_logger,
)
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)


class TestAuthenticationApi(unittest.TestCase):

    log = set_logger("Authentication API Tests")
    users_collection = tc.COLLECTIONS['users']
    sut_config = Config()
    mock_data = None
    admin_auth = None
    coder_auth = None
    mongodb_client = get_mongodb_client()


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication api test")
        cls.mock_data = setupMockData(cls.mongodb_client)
        cls.admin_auth = get_auth(cls.mock_data.qa_admin_user['username'], cls.mock_data.qa_admin_user['password'])
        cls.coder_auth = get_auth(cls.mock_data.qa_coder_user['username'], cls.mock_data.qa_coder_user['password'])


    def test_login_happy(self):
        """
        Arrange:
            get admin user basic auth (username & password)
        Act:
            call login api enpoint with basic auth
        Assert:
            check that we get 200 resp and get a user object with a token not expring till expiry time
        """
        self.mock_data = resetMockData(self.mongodb_client)
        basic_auth = HTTPBasicAuth(self.mock_data.qa_admin_user["username"], self.mock_data.qa_admin_user["password"])
        resp = requests.post(url=tc.HOST_SERVER + tc.AUTH_PATHS['login'], auth=basic_auth)
        # assert we recieved a OK response
        self.assertEqual(resp.status_code,200)
        json_resp = resp.json()
        # check user attributes
        self.assertEqual(json_resp.get('username'),self.mock_data.qa_admin_user.get('username'))
        self.assertEqual(json_resp.get('email'),self.mock_data.qa_admin_user.get('email'))
        self.assertEqual(json_resp.get('full_name'),self.mock_data.qa_admin_user.get('name'))
        self.assertEqual(json_resp.get('role'),self.mock_data.qa_admin_user.get('role'))
        self.assertEqual(json_resp.get('status'),self.mock_data.qa_admin_user.get('status'))
        # check that token_expiration is equal to config
        self.assertEqual(json_resp.get('token_expiration'),Config.TOKEN_EXPIRE_DELTA)


    @parameterized.expand([
        ('admin'),
        ('coder'),
    ])
    def test_jwt_token(self, usertype):
        """
        Arrange:
            using basic auth via admin user
        Act:
            invoking login api endpoint to get decoded JWT
        Assert:
            that the JWT token claims contain user type and role
            and the the token expires at the configured time
        """
        self.mock_data = resetMockData(self.mongodb_client)
        if usertype == 'admin':
            user = self.mock_data.qa_admin_user
        elif usertype == 'coder':
            user = self.mock_data.qa_coder_user
        else:
            user = None
        basic_auth = HTTPBasicAuth(user["username"], user["password"])
        resp = requests.post(url=tc.HOST_SERVER + tc.AUTH_PATHS['login'], auth=basic_auth)
        # decode JWT token using secret key and HS256 algorithm
        decoded_jwt = jwt.decode(resp.json().get('token'), key=self.sut_config.SECRET_KEY, algorithms=['HS256'])
        self.log.info("Sample user token:\n"+str(decoded_jwt))
        # test that user_claims type and role equal that of user
        user_claims = decoded_jwt.get('user_claims')
        self.assertEqual(user_claims.get('role'),user.get('role'))
        self.assertEqual(user_claims.get('type'),user.get('type'))
        # test that expires in configured seconds (within 10 seconds of)
        expires_in_seconds = (datetime.fromtimestamp(decoded_jwt.get('exp')) - datetime.now()).total_seconds()
        config_expires_in_seconds = Config.TOKEN_EXPIRE_DELTA*60
        self.assertAlmostEqual(expires_in_seconds,config_expires_in_seconds,delta=10)


    @unittest.skip('Failing due to not able to Authenticate with Email Server')
    def test_forgot_password_happy(self):
        """
        Arrange:
            setup endpoint with email and password data
        Act:
            call endpoint
        Assert:
            assert 200 status code
        """
        path = tc.AUTH_PATHS['forgot_password']
        data = {
            "email": self.mock_data.qa_admin_user.get('email'),
            "password": self.mock_data.qa_admin_user.get('password')
        }
        resp = requests.post(url=tc.HOST_SERVER + path, json=data)
        self.mock_data = resetMockData(self.mongodb_client)
        self.assertEqual(resp.status_code,200)


    def test_can_create_valid_token(self):
        """
        Testing out ability to create a valid token
        """
        auth = create_auth(self.mock_data.qa_admin_user['username'], tc.ADMIN_CLAIMS, 60)
        resp = requests.get(url=tc.HOST_SERVER + tc.AUTH_PATHS['get_users'], headers=auth)
        self.assertEqual(resp.status_code, 200)


    @parameterized.expand(secure_enpoints)
    def test_cannot_get_endpoint_without_valid_token(self, path, method, usertype, authorized):
        """
        Arrange:
            Getting each endpoint in api and whether we believe our usertype can access the endpoint
        Act:
            calling the list of endpoints for specified method and usertype
        Assert:
            that the resp status code matches up with whether we expected this usertype was authoriezed for this
            endpoint
        """
        if usertype == 'admin':
            auth = self.admin_auth
        elif usertype == 'coder':
            auth = self.coder_auth
        else:
            auth = {}
        resp = request_cmd(method=method, url=tc.HOST_SERVER + path,headers=auth)
        if authorized:
            self.assertNotIn(resp.status_code, [401,403])
        else:
            self.assertIn(resp.status_code, [401,403])


    def test_cannot_get_users_with_expired_token(self):
        """
        Arrange:
            setup auth token only valid for 1 second and waiting 2 seconds
        Act:
            calling authenticated endpoint
        Assert:
            asserting that we get a 401 authentication error
        """
        # setting token only valid for 1 second but then using it after 2 seconds
        auth = create_auth(self.mock_data.qa_admin_user['username'], tc.ADMIN_CLAIMS, 1)
        time.sleep(2)
        resp = requests.get(url=tc.HOST_SERVER + tc.AUTH_PATHS['get_users'], headers=auth)
        self.assertEqual(resp.status_code, 401)


    def test_get_users_happy(self):
        """
        Arrange:
            api endpoint
        Act:
            call endpoint
        Assert:
            that list of sorted ids are equal between get users endpoint and DB
        """
        # test number of users matches and usertype
        path = tc.AUTH_PATHS['get_users']
        resp = requests.get(url=tc.HOST_SERVER + path, headers=self.admin_auth)
        self.assertEqual(resp.status_code,200)
        api_users = resp.json().get("users")
        api_users = [u['username'] for u in api_users]
        api_users.sort()
        # get users straight from db where status not equal to Deleted (i.e., active users)
        db_users = self.mongodb_client[app_const.USERS_COLLECTION].\
            find({auth_const.STATUS: {auth_const.NE: auth_const.DELETED}})
        db_users = list(u['username'] for u in db_users)
        db_users.sort()
        self.assertListEqual(api_users,db_users)


    def test_get_user_happy(self):
        """
        Get single suer and assert on several attributes
        """
        path = tc.AUTH_PATHS['get_user'].replace('<user_id>', str(self.mock_data.qa_coder_user['_id']))
        resp = requests.get(url=tc.HOST_SERVER + path, headers=self.admin_auth)
        user = resp.json()
        self.assertEqual(user['email'],self.mock_data.qa_coder_user['email'])
        self.assertEqual(user['role'],self.mock_data.qa_coder_user['role'])
        self.assertEqual(user['status'],self.mock_data.qa_coder_user['status'])
        self.assertEqual(user['type'],self.mock_data.qa_coder_user['type'])
        self.assertEqual(user['username'],self.mock_data.qa_coder_user['username'])


    @unittest.skip('Failing due to not able to Authenticate with Email Server')
    def test_add_user_happy(self):
        """
        Arrange:
            create a new user to add
        Act:
            call create user api enpoint with auth and user
        Assert:
            we get OK response and user in DB
        """
        test_user = sample_test_users['test_coder']
        path = tc.AUTH_PATHS['add_user']
        resp = requests.post(url=tc.HOST_SERVER + path,json=test_user, headers=self.admin_auth)
        # verify user in DB
        user = self.mongodb_client[self.users_collection].find_one({"username": test_user['username']})
        self.assertEqual(user['username'],test_user['username'])
        # remove added test user
        self.mongodb_client[self.users_collection].delete_one({"username": test_user['username']})
        # assertions
        self.assertEqual(200,resp.status_code)
        # currently not addding
        added_user = self.mongodb_client[tc.COLLECTIONS['users']].find_one({'username':test_user['username']})
        self.assertIsNotNone(added_user)


    def test_user_cannot_be_added_with_faulty_args(self):
        """
        If user is missing a needed arg assert we will fail to add user
        """
        test_coder = sample_test_users['test_coder']
        del test_coder['role']
        path = tc.AUTH_PATHS['add_user']
        resp = requests.post(url=tc.HOST_SERVER + path,json=test_coder, headers=self.admin_auth)
        self.assertEqual(400,resp.status_code)


    def test_add_duplicate_user_fails(self):
        """
        Arrange:
            Create a user with the same username initially
        Act:
            Create that same user via the api
        Assert:
            that we cannot add user cause we already have a user of the same username
        """
        sample_user = sample_test_users['test_coder']
        self.mongodb_client[self.users_collection].insert_one(sample_user)
        del sample_user['_id']
        path = tc.AUTH_PATHS['add_user']
        resp = requests.post(url=tc.HOST_SERVER + path,json=sample_user, headers=self.admin_auth)
        self.log.info("Removing added test user/s")
        self.mongodb_client[self.users_collection].delete_many({"username": sample_user['username']})
        self.assertEqual(409,resp.status_code)


    def test_able_to_remove_user_happy(self):
        """
        Asserting we can remove a user via confirming status is equal to 'Deleted'
        """
        sample_user = sample_test_users['test_coder']
        inserted_id = self.mongodb_client[self.users_collection].insert_one(sample_user).inserted_id
        # 'delete' user
        remove_user_path = tc.AUTH_PATHS['remove_user'].replace('<user_id>', str(inserted_id))
        resp = requests.put(url=tc.HOST_SERVER + remove_user_path, headers=self.admin_auth)
        self.assertEqual(200,resp.status_code)
        # assert that removed user is still present in mongodb but has status equal to 'Deleted'
        sample_user_status = self.mongodb_client[self.users_collection].find_one({'_id':inserted_id})['status']
        self.assertEqual('Deleted',sample_user_status)
        # cleanup: remove mock sample user
        self.mongodb_client[self.users_collection].delete_one({'_id':inserted_id})


    def test_able_to_edit_user_happy(self):
        """
        Test able to edit user
        """
        # first insert new user to be removed
        sample_coder = sample_test_users['test_coder']
        inserted_id = self.mongodb_client[self.users_collection].insert_one(sample_coder).inserted_id
        edit_user_path = tc.AUTH_PATHS['edit_user'].replace('<user_id>', str(inserted_id))
        # perform update to admin
        update = {'type':'Admin','role':'Admin'}
        resp = requests.put(url=tc.HOST_SERVER + edit_user_path, json=update, headers=self.admin_auth)
        self.assertEqual(200,resp.status_code)
        sample_user_updated = self.mongodb_client[self.users_collection].find_one({'_id':inserted_id})
        # remove mock sample user
        self.mongodb_client[self.users_collection].delete_one({'_id': inserted_id})
        # perform assertion
        self.assertEqual('Admin',sample_user_updated['type'])
        self.assertEqual('Admin',sample_user_updated['role'])


    @unittest.skip('FLAKY')
    def test_password_change_happy(self):
        """
        Testing able to change password (then restoring to original)
        """
        # note change password is based on the user with the identity of the authorization token
        self.mock_data = resetMockData(self.mongodb_client)
        original_password = self.mock_data.qa_admin_user['password']
        new_password = "new password"
        user = self.mock_data.qa_admin_user
        path = tc.AUTH_PATHS['change_password']
        resp = requests.put(url=tc.HOST_SERVER + path,json={"password":new_password}, headers=self.admin_auth)
        self.assertEqual(resp.status_code, 202)
        # get updated password from mongodb
        new_password_hashed = self.mongodb_client[self.users_collection]\
            .find_one({'username':user['username']})['password']
        # restore original password
        original_hashed_password = get_encrypted_password(original_password)
        self.mongodb_client[self.users_collection]\
            .update_one({'username':user['username']}, {"$set": {"password": original_hashed_password}})
        # perform assertion
        self.assertTrue(check_password_hash(new_password_hashed,new_password))


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication api test")
        tearDownMockData(cls.mongodb_client)



if __name__ == '__main__':
    unittest.main()