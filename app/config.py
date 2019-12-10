import os
import app_secrets as secrets

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base Config that is used by Production, Development and Testing Environments.
    """

    SECRET_KEY = secrets.SECRET_KEY
    RESET_PASSWORD_KEY = secrets.RESET_PASSWORD_KEY
    MONGO_PORT = 27017
    MICROSERVICE_DB = secrets.MICROSERVICE_DB_NAME
    REVIEWTOOL_DB = secrets.REVIEWTOOL_DB_NAME
    HOST_PORT = 5000
    TOKEN_EXPIRE_DELTA = secrets.TOKEN_EXPIRY_TIME
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 465
    MAIL_USE_SSL = True
    MAIL_USERNAME = secrets.MAIL_USERNAME
    MAIL_SENDER = secrets.MAIL_SENDER
    MAIL_PASSWORD = secrets.MAIL_PASSWORD


class DevelopmentConfig(Config):
    """
    Inherits data from Base Config and is used by Development Environment
    """

    DEBUG = True
    HOST_IP = "0.0.0.0"
    MONGO_IP = secrets.MONGO_DB_IP  # API Gate
    API_GATEWAY_URL = "https://8eeeepmweg.execute-api.us-east-1.amazonaws.com/"
    API_GATEWAY_STAGE = 'dev'
    RESET_PASSWORD_LINK = API_GATEWAY_URL+API_GATEWAY_STAGE+"/auth/reset-password"
    HOMEPAGE_URL = f"http://10.10.5.68:3000"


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
config_by_env = dict(dev=DevelopmentConfig, prod=ProductionConfig,
                     test=TestingConfig)