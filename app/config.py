import os
import app_secrets as secrets
import logging as log

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base Config that is used by Production, Development and Testing Environments.
    """

    DEBUG = True
    SECRET_KEY = secrets.SECRET_KEY
    RESET_PASSWORD_KEY = secrets.RESET_PASSWORD_KEY
    MONGO_PORT = secrets.MONGO_PORT
    MICROSERVICE_DB = secrets.MICROSERVICE_DB_NAME
    HOST_PORT = secrets.HOST_PORT
    TOKEN_EXPIRE_DELTA = secrets.TOKEN_EXPIRY_TIME
    MAIL_SERVER = secrets.MAIL_SERVER
    MAIL_PORT = secrets.MAIL_PORT
    MAIL_USE_TLS = secrets.MAIL_USE_TLS
    MAIL_USE_SSL = secrets.MAIL_USE_SSL
    MAIL_USERNAME = secrets.MAIL_USERNAME
    MAIL_SENDER = secrets.MAIL_SENDER
    MAIL_PASSWORD = secrets.MAIL_PASSWORD
    PROVIDER = secrets.PROVIDER
    S3_SIGNED_URL_EXPIRATION = secrets.S3_SIGNED_URL_EXPIRATION
    LOG_LEVEL = log.INFO
    HOST_IP = secrets.HOST_IP
    MONGO_IP = secrets.MONGO_DB_IP
    API_GATEWAY_URL = secrets.API_GATEWAY_URL
    FORGOT_PASSWORD_LINK = API_GATEWAY_URL+secrets.FORGOT_PASSWORD_LINK
    RESET_PASSWORD_LINK = API_GATEWAY_URL+secrets.RESET_PASSWORD_LINK
    HOMEPAGE_URL = secrets.HOMEPAGE_URL
    ENVIRONMENT = secrets.ENVIRONMENT