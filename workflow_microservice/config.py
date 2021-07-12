import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
dotenv_path = os.path.join(BASE_DIR,'.env')
load_dotenv(dotenv_path)

class Config:
    """
    Base Config that is used by Production, Development and Testing Environments.
    Using .env file to load environmental variables for application
    """
    DEBUG = True
    HOST_IP = "0.0.0.0"
    SECRET_KEY = os.environ.get("APP_WORKFLOW_SECRET_KEY")
    RESET_PASSWORD_KEY = os.environ.get("APP_WORKFLOW_RESET_PASSWORD_KEY")
    MONGO_PORT = os.environ.get("MICROSERVICE_PORT_MONGODB")
    MONGO_USER = os.environ.get("MONGO_INITDB_ROOT_USER")
    MONGO_PASSWORD = os.environ.get("MONGO_INITDB_ROOT_PASSWORD")
    REDIS_PORT = int(os.environ.get('REDIS_PORT', 6379))
    MICROSERVICE_DB = os.environ.get("APP_MONGODB_DB_NAME")
    HOST_PORT = int(os.environ.get("APP_WORKFLOW_HOST_PORT"))
    TOKEN_EXPIRE_DELTA = int(os.environ.get("APP_WORKFLOW_TOKEN_EXPIRY_TIME"))
    REFRESH_TOKEN_EXPIRE_DELTA = int(os.environ.get("APP_WORKFLOW_REFRESH_TOKEN_EXPIRY_TIME"))
    MAIL_SERVER = os.environ.get("APP_WORKFLOW_MAIL_SERVER")
    MAIL_PORT = int(os.environ.get("APP_WORKFLOW_MAIL_PORT"))
    MAIL_USE_TLS = os.environ.get("APP_WORKFLOW_MAIL_USE_TLS") in "True"
    MAIL_USE_SSL = os.environ.get("APP_WORKFLOW_MAIL_USE_SSL") in "True"
    MAIL_USERNAME = os.environ.get("APP_WORKFLOW_MAIL_USERNAME")
    MAIL_SENDER = os.environ.get("APP_WORKFLOW_MAIL_SENDER")
    MAIL_PASSWORD = os.environ.get("APP_WORKFLOW_MAIL_PASSWORD")
    PROVIDER = os.environ.get("APP_WORKFLOW_CLOUD_PLATFORM")
    AWS_ACCESS_KEY = os.environ.get("APP_AWS_ACCESS_KEY")
    AWS_SECRET_KEY = os.environ.get("APP_AWS_SECRET_KEY")
    AWS_ENVIRONMENT_BUCKET = os.environ.get("APP_AWS_ENVIRONMENT_BUCKET")
    S3_SIGNED_URL_EXPIRATION = os.environ.get("APP_WORKFLOW_S3_SIGNED_URL_EXPIRATION")
    LOG_LEVEL = os.environ.get("APP_WORKFLOW_LOG_LEVEL")
    API_GATEWAY_URL = os.environ.get("TF_API_GATEWAY_URL_WORKFLOW")
    MONGO_IP = os.environ.get("MICROSERVICE_HOSTNAME_MONGODB")
    REDIS_HOST = os.environ.get('REDIS_HOST', '127.0.0.1')
    RESET_PASSWORD_LINK = API_GATEWAY_URL + "/auth/reset-password"
    FORGOT_PASSWORD_LINK = API_GATEWAY_URL + "/auth/forgot-password"
    HOMEPAGE_URL = "http://" + os.environ.get("MICROSERVICE_HOSTNAME_REVIEW_TOOL") + ":" + os.environ.get("MICROSERVICE_PORT_REVIEW_TOOL")
    ENVIRONMENT = os.environ.get("ENV")
    SFTP_BUCKET = os.environ.get("SFTP_BUCKET_NAME")
    KINESIS_API_GATEWAY_BASE_URL = os.environ.get("TF_API_GATEWAY_URL_KINESIS")
    KINESIS_STREAM_NAME = os.environ.get("KINESIS_STREAM_NAME")
    KINESIS_API_BASE_URL = KINESIS_API_GATEWAY_BASE_URL + "/streams/"
    EASYOCR_API_KEY = os.environ.get("EASYOCR_INSTANCE_API_KEY")
    ACTIVATE_LEGACY_RULES = os.environ.get("ACTIVATE_LEGACY_RULES") in "True"
    ACTIVATE_ICD_MODEL = os.environ.get("ACTIVATE_ICD_MODEL") in "True"
    EXECUTING_UNIT_TESTS = os.environ.get("EXECUTING_UNIT_TESTS") == "True"

