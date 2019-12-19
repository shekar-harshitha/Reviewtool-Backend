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

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base Config that is used by Production, Development and Testing Environments.
    """

    SECRET_KEY = secrets.SECRET_KEY
    RESET_PASSWORD_KEY = secrets.RESET_PASSWORD_KEY
    MONGO_PORT = secrets.MONGO_PORT
    MICROSERVICE_DB = secrets.MICROSERVICE_DB_NAME
    HOST_PORT = secrets.HOST_PORT
    TOKEN_EXPIRE_DELTA = secrets.TOKEN_EXPIRY_TIME
    MAIL_SERVER = secrets.MAIL_SERVER
    MAIL_PORT = secrets.MAIL_PORT
    MAIL_USE_SSL = secrets.MAIL_USE_SSL
    MAIL_USERNAME = secrets.MAIL_USERNAME
    MAIL_SENDER = secrets.MAIL_SENDER
    MAIL_PASSWORD = secrets.MAIL_PASSWORD
    PROVIDER = secrets.PROVIDER
    S3_SIGNED_URL_EXPIRATION = secrets.S3_SIGNED_URL_EXPIRATION


class DevelopmentConfig(Config):
    """
    Inherits data from Base Config and is used by Development Environment
    """

    DEBUG = True
    HOST_IP = secrets.HOST_IP
    MONGO_IP = secrets.MONGO_DB_IP  # API Gate
    API_GATEWAY_URL = secrets.API_GATEWAY_URL
    API_GATEWAY_STAGE = secrets.API_GATEWAY_STAGE
    RESET_PASSWORD_LINK = API_GATEWAY_URL+API_GATEWAY_STAGE+secrets.RESET_PASSWORD_LINK
    HOMEPAGE_URL = secrets.HOMEPAGE_URL


class TestingConfig(Config):
    """
    Inherits data from Base Config and is used by Testing Environment
    """

    DEBUG = True
    MONGO_DB_TESTING = secrets.MONGO_DB_TESTING


class ProductionConfig(Config):
    """
    Inherits data from Base Config and is used by Production Environment
    """

    DEBUG = False


# Environment to Config Mapper
config_by_env = dict(dev=DevelopmentConfig, prod=ProductionConfig, test=TestingConfig)

```
- Also you will need to copy app_secrets.py file in the \<ProjectDir\>/app directory.
- The app_secrets.py file will look like below.
```javascript
SECRET_KEY = "<secret_key>"
RESET_PASSWORD_KEY = "<reset_password_key>"

MICROSERVICE_DB_NAME = "<db_name>"
MONGO_DB_TESTING = "<db_name>"
TOKEN_EXPIRY_TIME = "<expiry_time>"

HOST_PORT = <host_port>
HOST_IP = "<host_ip>"

MONGO_DB_IP = "<database_ip>"
MONGO_PORT = <database_port>

RESET_PASSWORD_LINK = "<reset_password_link>"
HOMEPAGE_URL = "<homepage_url>"

MAIL_SERVER = "<mail_server>"
MAIL_PORT = <mail_port>
MAIL_PASSWORD = "<mail_password>"
MAIL_USERNAME = "<mail_username>"
MAIL_SENDER = "<mail_sender>"
MAIL_USE_SSL = <bool>

PROVIDER = "<provide>"
S3_SIGNED_URL_EXPIRATION = <expiration>

API_GATEWAY_URL = "<api_gw_url>"
API_GATEWAY_STAGE = "<api_gw_stage>"

```
- After everything is done, you need to run python3 manage.py run, and this will start the MicroService Flask Server.



### IMPORTANT NOTE:
We will remove this app_secrets.py file when this thing will be deployed in production. Currently the Project on ADO has config.py file in which all variables have stubs against them.
These stubs are replaced by Jenkins with actual values.
So this app_secrets.py file is only used by DEV people.