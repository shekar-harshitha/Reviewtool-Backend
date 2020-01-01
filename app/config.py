import os
import logging as log

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base Config that is used by Production, Development and Testing Environments.
    """
    SECRET_KEY = '<WORKFLOW_SECRET_KEY>'
    RESET_PASSWORD_KEY = '<WORKFLOW_RESET_PASSWORD_KEY>'
    MONGO_PORT = '<WORKFLOW_MONGO_PORT>'
    MICROSERVICE_DB = '<WORKFLOW_MICROSERVICE_DB_NAME>'
    HOST_PORT = '<WORKFLOW_HOST_PORT>'
    TOKEN_EXPIRE_DELTA = '<WORKFLOW_TOKEN_EXPIRY_TIME>'
    MAIL_SERVER = '<WORKFLOW_MAIL_SERVER>'
    MAIL_PORT = '<WORKFLOW_MAIL_PORT>'
    MAIL_USE_TLS = '<MAIL_USE_TLS>'
    MAIL_USE_SSL = '<MAIL_USE_SSL>'
    MAIL_USERNAME = '<WORKFLOW_MAIL_USERNAME>'
    MAIL_SENDER = '<WORKFLOW_MAIL_SENDER>'
    MAIL_PASSWORD = '<WORKFLOW_MAIL_PASSWORD>'
    PROVIDER = '<CLOUD_PLATFORM>'
    S3_SIGNED_URL_EXPIRATION = '<S3_SIGNED_URL_EXPIRATION>'
    LOG_LEVEL = '<LOG_LEVEL>'


class DevelopmentConfig(Config):
    """
    Inherits data from Base Config and is used by Development Environment
    """
    DEBUG = True
    HOST_IP = "0.0.0.0"
    MONGO_IP = '<MONGO_DB_IP>'
    API_GATEWAY_URL = '<API_GATEWAY_URL>'
    API_GATEWAY_STAGE = '<API_GATEWAY_STAGE>'
    RESET_PASSWORD_LINK = API_GATEWAY_URL+API_GATEWAY_STAGE+"/auth/reset-password"
    FORGOT_PASSWORD_LINK = API_GATEWAY_URL+API_GATEWAY_STAGE+"/auth/forgot-password"
    HOMEPAGE_URL = '<HOMEPAGE_URL>'


class TestingConfig(Config):
    """
    Inherits data from Base Config and is used by Testing Environment
    """
    DEBUG = True
    MONGO_DB = "testing_db"


class ProductionConfig(Config):
    """
    Inherits data from Base Config and is used by Production Environment
    """
    DEBUG = False


# Environment to Config Mapper
config_by_env = dict(dev=DevelopmentConfig, prod=ProductionConfig, test=TestingConfig)