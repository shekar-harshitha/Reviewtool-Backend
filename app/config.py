import os
import app_secrets as secrets


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base Config that is used by Production, Development and Testing Environments.
    """

    SECRET_KEY = secrets.SECRET_KEY
    MONGO_IP = (
        "127.0.0.1"
    )  # API Gateway Endpoint on top of MongoDB microservice to be added here once deployment takes place via Jenkins and Terraform
    MONGO_PORT = 27017
    MICROSERVICE_DB = secrets.MICROSERVICE_DB_NAME
    REVIEWTOOL_DB = secrets.REVIEWTOOL_DB_NAME
    HOST_PORT = 5000
    TOKEN_EXPIRE_DELTA = secrets.TOKEN_EXPIRY_TIME


class DevelopmentConfig(Config):
    """
    Inherits data from Base Config and is used by Development Environment
    """

    DEBUG = True
    HOST_IP = "0.0.0.0"
    MONGO_IP = "54.86.191.194"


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
