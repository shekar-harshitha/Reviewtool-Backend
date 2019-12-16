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
- Also you will need to copy app_secrets.py file in the \<ProjectDir\>.
- The app_secrets.py file will look like below.
```javascript
SECRET_KEY = "<secret_key>"
RESET_PASSWORD_KEY = "<reset_password_key>"

MICROSERVICE_DB_NAME = "<db_name>"
REVIEWTOOL_DB_NAME = "<db_name>"
TOKEN_EXPIRY_TIME = "<expiry_time>"

MONGO_DB_IP = "<database_ip>"
RESET_PASSWORD_LINK = "<reset_password_link>"
MAIL_PASSWORD = "<mail_password>"
MAIL_USERNAME = "<mail_username>"
MAIL_SENDER = "<mail_sender>"

```
- After everything is done, you need to run python3 manage.py run, and this will start the MicroService Flask Server.
