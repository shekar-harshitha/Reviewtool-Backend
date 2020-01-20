# Workflow MicroService

The Workflow microservice (or WFM) exposes several API endpoints that essentially focus on providing workflow related features for medical records that need to be processed by Medical Coders via the review tool.
While the Review Tool is the primary consumer for WFM, other services such as OCR & NLP also make use of endpoints to save & fetch data.

The WFM is currently the only microservice that accesses the underlying storage layer (MongoDB)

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
    HOST_IP = "0.0.0.0"
    SECRET_KEY = "<APP_WORKFLOW_SECRET_KEY>"
    RESET_PASSWORD_KEY = "<APP_WORKFLOW_RESET_PASSWORD_KEY>"
    MONGO_PORT = "<MICROSERVICE_PORT_MONGODB>"
    MICROSERVICE_DB = "<APP_MONGODB_DB_NAME>"
    HOST_PORT = "<APP_WORKFLOW_HOST_PORT>"
    TOKEN_EXPIRE_DELTA = "<APP_WORKFLOW_TOKEN_EXPIRY_TIME>"
    MAIL_SERVER = "<APP_WORKFLOW_MAIL_SERVER>"
    MAIL_PORT = "<APP_WORKFLOW_MAIL_PORT>"
    MAIL_USE_TLS = "<APP_WORKFLOW_MAIL_USE_TLS>"
    MAIL_USE_SSL = "<APP_WORKFLOW_MAIL_USE_SSL>"
    MAIL_USERNAME = "<APP_WORKFLOW_MAIL_USERNAME>"
    MAIL_SENDER = "<APP_WORKFLOW_MAIL_SENDER>"
    MAIL_PASSWORD = "<APP_WORKFLOW_MAIL_PASSWORD>"
    PROVIDER = "<APP_WORKFLOW_CLOUD_PLATFORM>"
    S3_SIGNED_URL_EXPIRATION = "<APP_WORKFLOW_S3_SIGNED_URL_EXPIRATION>"
    LOG_LEVEL = "<APP_WORKFLOW_LOG_LEVEL>"
    API_GATEWAY_URL = "<TF_API_GATEWAY_URL_WORKFLOW>"
    MONGO_IP = "<MICROSERVICE_HOSTNAME_MONGODB>"
    RESET_PASSWORD_LINK = API_GATEWAY_URL + "/auth/reset-password"
    FORGOT_PASSWORD_LINK = API_GATEWAY_URL + "/auth/forgot-password"
    HOMEPAGE_URL = "http://" + "<MICROSERVICE_HOSTNAME_REVIEW_TOOL>" + ":" + "<MICROSERVICE_PORT_REVIEW_TOOL>"
    ENVIRONMENT = "<ENV>"
    SFTP_BUCKET = "<SFTP_BUCKET_NAME>"
    KINESIS_API_GATEWAY_BASE_URL = "<TF_API_GATEWAY_URL_KINESIS>"
    KINESIS_STREAM_NAME = "<KINESIS_STREAM_NAME>"
    KINESIS_API_BASE_URL = KINESIS_API_GATEWAY_BASE_URL + "/streams/"

```
- Also you will need to copy app_secrets.py file in the \<ProjectDir\>/app directory.
- The app_secrets.py file will look like below.
```javascript
HOST_IP = "<host_ip>"
SECRET_KEY = "<secret_key>"
RESET_PASSWORD_KEY = "<reset_password_key>"
MONGO_PORT = <database_port>
MICROSERVICE_DB = "<db_name>"
HOST_PORT = <host_port>
TOKEN_EXPIRE_DELTA = "<expiry_time>"
MAIL_SERVER = "<mail_server>"
MAIL_PORT = <mail_port>
MAIL_USE_TLS = <bool>
MAIL_USE_SSL = <bool>
MAIL_USERNAME = "<mail_username>"
MAIL_SENDER = "<mail_sender>"
MAIL_PASSWORD = "<mail_password>"
PROVIDER = "<provide>"
S3_SIGNED_URL_EXPIRATION = <expiration>
LOG_LEVEL = "<APP_WORKFLOW_LOG_LEVEL>"
API_GATEWAY_URL = "<api_gw_url>"
MONGO_IP = "<database_ip>"
RESET_PASSWORD_LINK = "<reset_password_link>"
FORGOT_PASSWORD_LINK = "<forgot_password_link>"
HOMEPAGE_URL = "<homepage_url>"
ENVIRONMENT = "<environment>"
SFTP_BUCKET = "<sftp_bucket>"
KINESIS_API_GATEWAY_BASE_URL = "<if_api_gateway_url_kinesis>"
KINESIS_STREAM_NAME = "<kinesis_stream_name>"
KINESIS_API_BASE_URL = KINESIS_API_GATEWAY_BASE_URL + "/streams/"

```
- After everything is done, you need to run python3 manage.py run, and this will start the MicroService Flask Server.
- To execute tests, you need to run python3 manage.py test


### IMPORTANT NOTE:
We will remove this app_secrets.py file when this thing will be deployed in production. Currently the Project on ADO has config.py file in which all variables have stubs against them.
These stubs are replaced by Jenkins with actual values.
So this app_secrets.py file is only used by DEV people.

# Flask code Structure
 - app
     - <sub_module> - APIs categorized into futher sub-apps/sub-modules
         - tests - contains the test cases
             - test_<sub_module>_constants.py - constants related to test
             - test_<sub_module>_data.py - helping methods to execute tests
             - test_<sub_module>.py - contains the test cases
         - constants.py - constants specific to sub-module
         - controller.py - routing
         - models.py - CRUD operations on storage layer (MongoDB)
         - views.py - business logic
     - config.py - all the configuration in the form of stubs based on environment, which would be set by CI/CD pipeline
     - constants.py - constants common to all sub-modules
     - logger.py - logger classes
     - manage.py - set up the flask env/app, set up the prefix routing for the APIs and creates a connection with storage layer
     - requirements.txt - contains the names and versions of all the python packages that are being used in whole code.