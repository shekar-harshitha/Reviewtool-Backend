# Workflow MicroService
Workflow MicroService provides authentication module for login so to get tokens to make request to other API's. It provides following API Calls.

- http://<host_ip>:<port>/auth/login
- http://<host_ip>:<port>/auth/getUsers


# How to make Login Request via Postman
Select Basic Auth from Authorization and provide the credentials i.e. username and password.
Use following URL to make request.

http://<host_ip>:<port>/auth/login

You will see a response like this if your account credentials are valid

```javascript
{
    "token": "<token>"
}
```
