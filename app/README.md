# Workflow MicroService

Workflow MicroService provides authentication module for login so to get tokens to make request to other API's. It provides following API Call.

- http://<host_ip>:<port>/auth/login
- http://<host_ip>:<port>/auth/forgot_password
- http://<host_ip>:<port>/auth/reset_password

# Deployment
You will need python3.7 to run this Project. Following are the steps which you need to execute for running Workflow MicroService.

- git clone "\<GIT PROJECT URL\>"
- Then change directory and move to \<ProjectDir\>/app folder using cd command. So if your directory name is Workflow_Microservice, you will do
```javascript
cd Workflow_Microservice/app
```
- Here you will run following command to install all the dependencies of this Project.
```javascript
pip3 install -r requirements.txt
```
- Then you need to copy your local config.py file and replace it with the Projects config.py file in the \<ProjectDir\>/app directory.
- Your local config.py will look like this.
```javascript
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
    SFTP_BUCKET = secrets.SFTP_BUCKET
    KINESIS_API_BASE_URL = secrets.KINESIS_API_BASE_URL
    KINESIS_STREAM_NAME = secrets.KINESIS_STREAM_NAME
    KINESIS_API_BASE_URL = KINESIS_API_BASE_URL + "/streams/"

```
- Also you will need to copy app_secrets.py file in the \<ProjectDir\>/app directory.
- The app_secrets.py file will look like below.
```javascript
SECRET_KEY = "eMX!9tBQh7wz$r9sjrme9zi9f/`NRV"
RESET_PASSWORD_KEY = "cFqmAhcx_/gmY2vaU>mY.8+dT,6e[a5;"

MICROSERVICE_DB_NAME = "iquartic"
MONGO_DB_TESTING = "testing_db"
TOKEN_EXPIRY_TIME = 20

HOST_PORT = 5000
HOST_IP = "0.0.0.0"

MONGO_DB_IP = "54.86.191.194"
MONGO_PORT = 27017

RESET_PASSWORD_LINK = "/auth/reset-password"
FORGOT_PASSWORD_LINK = "/auth/forgot-password"
HOMEPAGE_URL = "http://10.10.5.68:3000"

MAIL_SERVER = "smtp.office365.com"
MAIL_PORT = 587
MAIL_PASSWORD = "Zag02785"
MAIL_USERNAME = "passwordreset@iquartic.com"
MAIL_SENDER = "passwordreset@iquartic.com"
MAIL_USE_TLS = True
MAIL_USE_SSL = False

PROVIDER = "AWS"
S3_SIGNED_URL_EXPIRATION = 1800

API_GATEWAY_URL = "https://8eeeepmweg.execute-api.us-east-1.amazonaws.com/dev"
ENVIRONMENT = "dev"

SFTP_BUCKET = "beta-iquartic-sftp-s3-bucket"

KINESIS_API_BASE_URL = "https://rn1hf1kuqd.execute-api.us-east-1.amazonaws.com/beta"
KINESIS_STREAM_NAME = "beta-iquartic-kinesis-status-data-stream"
KINESIS_API_BASE_URL = KINESIS_API_BASE_URL +"/streams/"

```
- After everything is done, you need to run python3 manage.py run, and this will start the MicroService Flask Server.



### IMPORTANT NOTE:
We will remove this app_secrets.py file when this thing will be deployed in production. Currently the Project on ADO has config.py file in which all variables have stubs against them.
These stubs are replaced by Jenkins with actual values.
So this app_secrets.py file is only used by DEV people.