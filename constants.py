# Response Messages
INVALID_TOKEN = {"message": "Provide a valid auth token."}
TOKEN_EXPIRED = {"message": "Token has expired. Please login again to get a new token."}
NOT_VERIFIED = {
    "message": "Unable to verify User. Please check your credentials and then retry login."
}
LOGOUT_MSG = {"message": "Logged Out Successfully!"}
PARAM_UNAVAILABLE = {"message": "Required parameter is not available"}
PARAM_INVALID = {'message': 'Invalid parameter'}

LOG_FILENAME = 'worklowMicroservice'

# Database Constants
MONGO_IP = "MONGO_IP"
MONGO_PORT = "MONGO_PORT"
MONGO_DB = "MONGO_DB"
SET = "$set"
INC = "$inc"
USERS_COLLECTION = "users"
COLORS_COLLECTION = "colors"
STAGES_COLLECTION = "workflows"
CONFIGURATION_COLLECTION = "configurations"
HOST_IP = "HOST_IP"
HOST_PORT = "HOST_PORT"
DEBUG = "DEBUG"
ENV = "ENV"
SECRET_KEY = "SECRET_KEY"


# METHODS
GET = "GET"
POST = "POST"
PUT = "PUT"


# TestCases Constants
TEST_LOGIN_USER = "testuser"
TEST_LOGIN_USER_PASSWORD = "testuser1234"

# Logging Constants
LOG_FILE_NAME = 'LOG_FILE_NAME'
LOG_FORMAT = 'LOG_FORMAT'
