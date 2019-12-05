# Workflow MicroService
Workflow MicroService provides authentication module for login so to get tokens to make request to other API's. It provides following API Call.

- http://<host_ip>:<port>/auth/login


### How to make Login Request via Postman
Select Basic Auth from Authorization and provide the credentials i.e. username and password.
Use following URL to make request.

http://<host_ip>:<port>/auth/login

You will see a response like this if your account credentials are valid

```javascript
{
    "email": "<email>",
    "name": "<full name>",
    "token": "<token>",
    "token_expiration": <expiry_time>>,
    "user_id": "<user_id>",
    "username": "<username>>"
}
```

Once a user is logged in successfully, a call is made from front-end to get the configurations, colors, users and stages. This API call is:

- http://<host_ip>:<port>/user-config/get-login-configurations/<user_id>

Here, user_id is the id of the logged in user. This user also requires a valid token to be present in the request.


### Important Note:
This project's config file reads from a secrets.py file which should pe placed in your local app directory like app/secrets.py
From this secrets.py file, some sensitive variables are pulled and set in Flask Config.
