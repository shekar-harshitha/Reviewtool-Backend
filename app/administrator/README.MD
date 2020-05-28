# How to use Admin API:
    - Login Required, please check Authentification folder README for more information (https://newwaveio.visualstudio.com/iQuartic/_git/Workflow-Microservice?path=%2F&version=GBfeature-10652-user-authentication&_a=contents)
    - Use token returned from login as bearer token to access Admin API (Admin User Type Required)
    - http://<host_ip>:<port>/get-users return all users info in the user database (except password)
    - http://<host_ip>:<port>/get-user/<id> return specific user info using ID (except password)
    - http://<host_ip>:<port>/remove-user/<id> remove specific user with that ID
    - http://<host_ip>:<port>/add-user input a request json with all information to add a user in the user collection(Username and Email are Required, and unique)
    - http://<host_ip>:<port>/edit-user input a request json with ID and edit info to update the info for the specific user with that ID.
    