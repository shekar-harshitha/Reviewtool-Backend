# Response Messages
INVALID_TOKEN = {"message": "Provide a valid auth token."}
TOKEN_EXPIRED = {"message": "Token has expired. Please login again to get a new token."}
NOT_VERIFIED = {
    "message": "Unable to verify User. Please check your credentials and then retry login."
}
LOGOUT_MSG = {"message": "Logged Out Successfully!"}
PARAM_UNAVAILABLE = {"message": "Required parameter is not available"}
PARAM_INVALID = {'message': 'Invalid parameter'}


# Authorization Constants
TOKEN = "token"
TOKEN_EXPIRE_DELTA = "TOKEN_EXPIRE_DELTA"
MONGO_ID = "_id"
LOGIN = "username"
PASSWORD = "password"
NAME = "name"
CREATION_TIME = "creation_time"
EXPIRY_TIME = "expiry_time"
UTF_8 = "UTF-8"
SECRET_KEY = "SECRET_KEY"
USER_ID = "user_id"
ID = "id"
AUTHORIZATION = "Authorization"

# Login Configurations Constants
STAGES = 'Stages'
COLORS = 'Colors'
USERS = 'Users'
CONFIGURATIONS = 'Configurations'
STAGE = 'label'
TAG = 'tag'
COLOR = 'color'
FRONTEND_SERVICE = "FrontEnd"

# Database Constants
MONGO_IP = "MONGO_IP"
MONGO_PORT = "MONGO_PORT"
MONGO_DB = "MONGO_DB"
SET = "$set"
INC = "$inc"
USERS_COLLECTION = "users"
COLORS_COLLECTION = "colors"
STAGES_COLLECTION = "workflows"
HOST_IP = "HOST_IP"
HOST_PORT = "HOST_PORT"
DEBUG = "DEBUG"
ENV = "ENV"


# METHODS
GET = "GET"
POST = "POST"
PUT = "PUT"


# TestCases Constants
TEST_LOGIN_USER = "testuser"
TEST_LOGIN_USER_PASSWORD = "testuser1234"