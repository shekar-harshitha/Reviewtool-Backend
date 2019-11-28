import os


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base Config that is used by Production, Development and Testing Environments.
    """

    SECRET_KEY = "eMX!9tBQh7wz$r9sjrme9zi9f/`NRV"
    MONGO_IP = "127.0.0.1" #API Gateway Endpoint on top of MongoDB microservice to be added here once deployment takes place via Jenkins and Terraform
    MONGO_PORT = 27017
    MONGO_DB = "iquartic"
    HOST_PORT = 5000
    TOKEN_EXPIRE_DELTA = 20
    LOG_FILE_NAME = 'app_logs.log'
    LOG_FORMAT = '%(asctime)s -- %(module)s -- %(levelname)s -- %(funcName)s:%(lineno)d -- %(message)s'


class DevelopmentConfig(Config):
    """
    Inherits data from Base Config and is used by Development Environment
    """

    DEBUG = True
    HOST_IP = "0.0.0.0"
    MONGO_IP = "52.3.225.222"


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
config_by_env = dict(dev=DevelopmentConfig,
                     prod=ProductionConfig, test=TestingConfig)
