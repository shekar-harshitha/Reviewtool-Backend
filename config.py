import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = 'eMX!9tBQh7wz$r9sjrme9zi9f/`NRV'
    MONGO_IP = '0.0.0.0'
    MONGO_PORT = 27017
    MONGO_DB = "iquartic"
    USERS_COLLECTION = "users"
    HOST_PORT = 5000


class DevelopmentConfig(Config):
    DEBUG = True
    HOST_IP = '0.0.0.0'
    MONGO_IP = '54.160.9.40'


class TestingConfig(Config):
    DEBUG = True
    MONGO_DB = "testing_db"


class ProductionConfig(Config):
    DEBUG = False


config_by_env = dict(
    dev=DevelopmentConfig,
    prod=ProductionConfig,
    test=TestingConfig
)
