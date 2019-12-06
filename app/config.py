import os
import app_secrets as secrets

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base Config that is used by Production, Development and Testing Environments.
    """

    SECRET_KEY = "eMX!9tBQh7wz$r9sjrme9zi9f/`NRV"
    RESET_PASSWORD_KEY = "cFqmAhcx_/gmY2vaU>mY.8+dT,6e[a5;"
    MONGO_PORT = 27017
    MICROSERVICE_DB = "iquartic"
    REVIEWTOOL_DB = "iquartic_reviewtool"
    HOST_PORT = 5000
    TOKEN_EXPIRE_DELTA = 20
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 465
    MAIL_USE_SSL = True
    MAIL_USERNAME = "iquartic@nbaysolutions.net"
    MAIL_SENDER = "iquartic@nbaysolutions.net"
    MAIL_PASSWORD = "_dZNv@]GM8w!xQX!"


class DevelopmentConfig(Config):
    """
    Inherits data from Base Config and is used by Development Environment
    """

    DEBUG = True
    HOST_IP = "0.0.0.0"
    MONGO_IP = "54.86.191.194"  # API Gate
    RESET_PASSWORD_LINK = f"http://{HOST_IP}:5000/auth/reset_password"
    HOMEPAGE_URL = f"http://{HOST_IP}:5000"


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
