import os
import logging as log

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base Config that is used by Production, Development and Testing Environments.
    """

    DEBUG = True
    HOST_IP = "0.0.0.0"
    SECRET_KEY = "eMX!9tBQh7wz$r9sjrme9zi9f/`NRV"
    RESET_PASSWORD_KEY = "cFqmAhcx_/gmY2vaU>mY.8+dT,6e[a5;"
    MONGO_PORT = 27017
    MICROSERVICE_DB = "iquartic"
    HOST_PORT = 5000
    TOKEN_EXPIRE_DELTA = "20"
    MAIL_SERVER = "smtp.office365.cosm"
    MAIL_PORT = "587"
    MAIL_USE_TLS = "True"
    MAIL_USE_SSL = "False"
    MAIL_USERNAME = "passwordreset@iquartic.com"
    MAIL_SENDER = "passwordreset@iquartic.com"
    MAIL_PASSWORD = "Zag02785"
    PROVIDER = "AWS"
    S3_SIGNED_URL_EXPIRATION = "1800"
    LOG_LEVEL = log.INFO
    API_GATEWAY_URL = "https://xf1yjx5jk9.execute-api.us-east-1.amazonaws.com/uat2"
    #MONGO_IP = "mongo-db-service"
    MONGO_IP = "127.0.0.1"
    RESET_PASSWORD_LINK = API_GATEWAY_URL + "/auth/reset-password"
    FORGOT_PASSWORD_LINK = API_GATEWAY_URL + "/auth/forgot-password"
    HOMEPAGE_URL = "http://" + "aaeec61f130c911eab9bf02889386075-395173145.us-east-1.elb.amazonaws.com" + ":" + "80"
    ENVIRONMENT = "uat2"
    SFTP_BUCKET = "${env.ENV}-${env.TEAM}-${env.TF_SFTP_BUCKET}"
    KINESIS_API_GATEWAY_BASE_URL = "https://4j5m9mm2rl.execute-api.us-east-1.amazonaws.com/uat2"
    KINESIS_STREAM_NAME = "${env.ENV}-${env.TEAM}-${env.TF_KINESIS_DATA_STREAM_STATUS}"
    KINESIS_API_BASE_URL = KINESIS_API_GATEWAY_BASE_URL + "/streams/"
