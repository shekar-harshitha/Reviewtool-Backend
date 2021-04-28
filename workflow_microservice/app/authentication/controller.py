# -*- coding: utf-8 -*-
"""authentication.controller.py

This module handles the api layer for all user authentication and CRUD methods.
"""
from flask import request, Blueprint, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity, jwt_refresh_token_required
from manage import app, admin_required

import constants as const
from app.authentication.views import (
    login_response,
    forgot_password_response,
    reset_password_view,
    reset_password_response,
    get_users_response,
    get_user_response,
    add_user_response,
    delete_user_response,
    update_user_response,
    change_password_response, refresh_user_token
)

auth = Blueprint(
    "authentication", __name__, template_folder="templates", static_folder="staticfiles"
)


@auth.route("/login", methods=[const.POST])
def login() -> (str, int):
    """
    Validate basic auth login.
    ---
    post:
        tags:
            - Auth
        description: Authenticate a user into the system by validating username and password using
            basic authentication, only active user or inactive user can login. deleted users are
            inaccessible. If the login user is inactive user, the login process will automatically
            change the status into active. Token expiration time will be in seconds.
        parameters: []
        responses:
            "200":
                description: 200 Authentication was successful
                content:
                    application/json:
                        schema:
                            title: Authorized user response
                            type: object
                            properties:
                                account_created:
                                    type: string
                                    example: 04/05/2020, 23:46
                                audit_frequency:
                                    type: string
                                    example: 0%
                                email:
                                    type: string
                                    example: oliver_escobar@mailinator.com
                                full_name:
                                    type: string
                                    example: oliver
                                role:
                                    type: string
                                    example: Admin
                                status:
                                    type: string
                                    example: Active
                                token:
                                    type: string
                                    example: eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpYXQiOjE1OTgyOT
                                        gxOTIsIm5iZiI6MTU5ODI5ODE5MiwianRpIjoiYjYyN2RjM2UtNThhYS00Zm
                                        FmLTkyN2ItZDk1NGI1MGExN2ZjIiwiZXhwIjoxNTk4Mjk5MzkyLCJpZGVudG
                                        l0eSI6IjVlOGE2ZGUwZGIxMDMxYWMyZTIyNGU1NyIsImZyZXNoIjpmYWxzZS
                                        widHlwZSI6ImFjY2VzcyIsInVzZXJfY2xhaW1zIjp7InR5cGUiOiJBZG1pbi
                                        IsInJvbGUiOiJBZG1pbiJ9fQ.IQr97rtJjc8DwfLjAFXYnlznFHNkzpnzzW8
                                        m5GLZ6tg
                                    description: JWT
                                token_expiration:
                                    type: integer
                                    format: int64
                                    example: 1200
                                    description: length in seconds for JWT expiration
                                type:
                                    type: string
                                    example: Admin
                                user_id:
                                    type: string
                                    example: 5e8a6de0db1031ac2e224e57
                                    description: Data base ID
                                username:
                                    type: string
                                    example: oliver
        security:
            - basicAuth: []
    """
    return login_response(request)


@auth.route("/refresh-token", methods=[const.GET])
@jwt_refresh_token_required
def refresh_token() -> (str, int):
    """
    Validate basic auth login.
    ---
    post:
        tags:
            - Auth
        description: Refreshes users access token using users refresh token.
        parameters: []
        responses:
            "200":
                description: 200 Authentication was successful
                content:
                    application/json:
                        schema:
                            title: Authorized user response
                            type: object
                            properties:
                                token:
                                    type: string
                                    example: eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpYXQiOjE1OTgyOT
                                        gxOTIsIm5iZiI6MTU5ODI5ODE5MiwianRpIjoiYjYyN2RjM2UtNThhYS00Zm
                                        FmLTkyN2ItZDk1NGI1MGExN2ZjIiwiZXhwIjoxNTk4Mjk5MzkyLCJpZGVudG
                                        l0eSI6IjVlOGE2ZGUwZGIxMDMxYWMyZTIyNGU1NyIsImZyZXNoIjpmYWxzZS
                                        widHlwZSI6ImFjY2VzcyIsInVzZXJfY2xhaW1zIjp7InR5cGUiOiJBZG1pbi
                                        IsInJvbGUiOiJBZG1pbiJ9fQ.IQr97rtJjc8DwfLjAFXYnlznFHNkzpnzzW8
                                        m5GLZ6tg
                                    description: JWT
                                token_expiration:
                                    type: integer
                                    format: int64
                                    example: 1200
                                    description: length in seconds for JWT expiration
                                user_id:
                                    type: string
                                    example: 5e8a6de0db1031ac2e224e57
                                    description: Data base ID
        security:
            - bearerAuth: []
    """
    return refresh_user_token()


@auth.route("/forgot-password", methods=[const.POST])
def forgot_password():
    """
    Forgot Password API Call
    Updates Users password,
    searches the user's collection based on email and password in the request,
    sends a confirmation email with an updated password,
    and set the status of the user to Inactive.
    ---
    post:
        tags:
            - Auth
        description: Updates Users password based on provided email and password.
            Sends a confirmation email with an updated password, and set the status of the user to
            Inactive.
        requestBody:
            content:
                application/json:
                    schema:
                        title: Forgot password Api Request
                        type: object
                        properties:
                            email:
                                type: string
                                required: true
                                format: email
                            password:
                                type: string
                                required: true
                                example: "12345"
        responses:
            "200":
                description:
                content:
                    application/json:
                        schema:
                            title: Forgot password Response
                            type: object
                            properties:
                                messages:
                                    type: string
                                    example: Email has been sent to your provided email address.
                                        Please check your email now.
        security: []
    """
    return forgot_password_response(request)


@auth.route("/reset-password", methods=[const.POST, const.GET])
def reset_password() -> (str, int):
    """
    DEPRECATED 19476
    Reset Password API Call
    ---
    get:
        deprecated: true
        tags:
            - Auth
        description: Display reset_password HTML template
        parameters:
            name: token
            in: query
            schema:
                type: string
        responses:
            "200":
                description: reset password html
                content:
                    application/json:
                        schema: {}
        security: {}
    post:
        deprecated: true
        tags:
            - Auth
        description: Reset the password for a given users email.
        parameters: []
        requestBody:
            content:
                multipart/form-data:
                    schema:
                        title: update password
                        type: object
                        properties:
                            password:
                                type: string
                                example: oliver
                                required: true
                            email:
                                type: string
                                format: email
                                required: true
        responses:
            "302":
                description: 302 redirect to home page
                content: {}
        security: []
    """
    if request.method == "GET":
        html_page, response = reset_password_view(request)
        response[const.URL] = app.config.get(const.RESET_PASSWORD_LINK)
        return render_template(html_page, result=response)

    return reset_password_response(request)


@auth.route("/get-users", methods=[const.GET])
@jwt_required
@admin_required
def get_users() -> (str, int):
    """
    Get all the users as a list of objects.
    Only Accessible to Admin user type.
    ---
    get:
        tags:
            - Auth
        description: Get all the users as a list of objects. Only Accessible by an Admin type user.
        parameters: []
        requestBody: {}
        responses:
            "200":
                description: 200 get all users was successful
                content:
                    application/json:
                        schema:
                            title: List of Users
                            type: object
                            properties:
                                users:
                                    type: array
                                    items:
                                        title: User
                                        type: object
                                        properties:
                                            account_created:
                                                type: string
                                                example: 04/05/2020, 23:46
                                            audit_frequency:
                                                type: string
                                                example: 0%
                                                enum:
                                                    - 0%
                                                    - 5%
                                                    - 25%
                                                    - 50%
                                                    - 75%
                                                    - 100%
                                            email:
                                                type: string
                                                format: email
                                                example: oliver_escobar@mailinator.com
                                            full_name:
                                                type: string
                                                example: oliver
                                            role:
                                                type: string
                                                example: Admin
                                                enum:
                                                    - Admin
                                                    - OCR Specialist
                                                    - OCR Auditor
                                                    - RA Coder
                                                    - RA Auditor
                                            status:
                                                type: string
                                                example: Active
                                                enum:
                                                    - Active
                                                    - inactive
                                                    - Deleted
                                            type:
                                                type: string
                                                example: Admin
                                                enum:
                                                    - Admin
                                                    - Reviewer
                                            user_id:
                                                type: string
                                                example: 5e8a6de0db1031ac2e224e57
                                                description: data base id
                                            username:
                                                type: string
                                                example: oliver
        security:
            - bearerAuth: []
    """
    return get_users_response()


@auth.route("/get-user/<user_id>", methods=[const.GET])
@jwt_required
@admin_required
def get_user(user_id: str) -> (str, int):
    """
    Get user by user ID.
    Only Accessible by an Admin type user.
    ---
    get:
        tags:
            - Auth
        description: Get user by user ID. Only Accessible by an Admin type user.
        parameters:
            - name: user_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: 200 Authentication was successful
                content:
                    application/json:
                        schema:
                            title: User
                            type: object
                            properties:
                                account_created:
                                    type: string
                                    example: 04/05/2020, 23:46
                                audit_frequency:
                                    type: string
                                    example: 0%
                                    enum:
                                        - 0%
                                        - 5%
                                        - 25%
                                        - 50%
                                        - 75%
                                        - 100%
                                email:
                                    type: string
                                    format: email
                                    example: oliver_escobar@mailinator.com
                                full_name:
                                    type: string
                                    example: oliver
                                role:
                                    type: string
                                    example: Admin
                                    enum:
                                        - Admin
                                        - OCR Specialist
                                        - OCR Auditor
                                        - RA Coder
                                        - RA Auditor
                                status:
                                    type: string
                                    example: Active
                                    enum:
                                        - Active
                                        - inactive
                                        - Deleted
                                type:
                                    type: string
                                    example: Admin
                                    enum:
                                        - Admin
                                        - Reviewer
                                user_id:
                                    type: string
                                    example: 5e8a6de0db1031ac2e224e57
                                    description: data base id
                                username:
                                    type: string
                                    example: oliver
        security:
            - bearerAuth: []
    """
    return get_user_response(user_id)


@auth.route("/add-user", methods=[const.POST])
@jwt_required
@admin_required
def add_user():
    """
    Add a user to the users collection,
    update new user's status as inactive,
    send an email to new user's registered email waiting for activation.
    Only Accessible by Admin type user.
    ---
    post:
        tags:
            - Auth
        description: Add a user in users collection, update new user''s status as inactive,
            send the email to new user''s registered email waiting for activation. Only
            Accessible by Admin type user.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema:
                        title: create new user
                        type: object
                        properties:
                            full_name:
                                type: string
                                example: oliver oliver
                            username:
                                type: string
                                example: Oliver
                            email:
                                type: string
                                format: email
                                example: oliver_escobar@mailinator.com
                            type:
                                type: string
                                example: Admin
                                enum:
                                    - Admin
                                    - Reviewer
                            role:
                                type: string
                                example: Admin
                                enum:
                                    - Admin
                                    - OCR Specialist
                                    - OCR Auditor
                                    - RA Coder
                                    - RA Auditor
                            audit_frequency:
                                type: string
                                example: 0%
                                default: 100%
                                enum:
                                    - 0%
                                    - 5%
                                    - 25%
                                    - 50%
                                    - 75%
                                    - 100%
        responses:
            "200":
                description: User Created
                content:
                    application/json:
                        schema:
                            title: User created Response
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: <USER EMAIL> is created, email is sent
                                user_id:
                                    type: string
                                    example: 5e8a6de0db1031ac2e224e57
        security:
            - bearerAuth: []
    """
    return add_user_response(request)


@auth.route("/edit-user/<user_id>", methods=[const.PUT])
@jwt_required
@admin_required
def update_user(user_id: str) -> (str, int):
    """
    Edit User api
    Edit a user by user id.
    Only Accessible from Admin type user.
    ---
    put:
        tags:
            - Auth
        description: Edit a user by user_id. Only Accessible from Admin type user.
        parameters:
            - name: user_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema:
                        title: User Object
                        type: object
                        properties:
                            email:
                                type: string
                                format: email
                                example: oliver_escobar@mailinator.com
                            type:
                                type: string
                                example: Admin
                                enum:
                                    - Admin
                                    - Reviewer
                            role:
                                type: string
                                example: Admin
                                enum:
                                    - Admin
                                    - OCR Specialist
                                    - OCR Auditor
                                    - RA Coder
                                    - RA Auditor
                            audit_frequency:
                                type: string
                                example: 0%
                                enum:
                                    - 0%
                                    - 5%
                                    - 25%
                                    - 50%
                                    - 75%
                                    - 100%
        responses:
            "200":
                description: 200 user update was successful
                content:
                    application/json:
                        schema:
                            title: update user response
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: updateExisting
        security:
            - bearerAuth: []
    """
    return update_user_response(user_id, request)


@auth.route("/remove-user/<user_id>", methods=[const.PUT])
@jwt_required
@admin_required
def remove_user(user_id: str) -> (str, int):
    """
    Update the status of a user to "deleted".
    ---
    put:
        tags:
            - Auth
        description: Update the status of a user to "deleted".
        parameters:
            - name: user_id
              in: path
              required: true
              schema:
                type: string
        responses: {}
        responses:
            "200":
                description: 200 user update was successful
                content:
                    application/json:
                        schema:
                            title: update user response
                            type: object
                            properties:
                                message:
                                    type: string
                                    example: 5e8a6de0db1031ac2e224e57
        security:
            - bearerAuth: []
    """
    return delete_user_response(user_id)


@auth.route("/change-password", methods=[const.PUT])
@jwt_required
def change_password() -> (str, int):
    """
    Change the current Users password. Identify the current user via JWT.
    ---
    put:
        tags:
            - Auth
        description: Change the current Users password. Identify the current user via JWT.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema:
                        title: update password
                        type: object
                        properties:
                            password:
                                type: string
                                example: oliver
                                required: true
        responses:
            "202":
                description: password successfully changed
                content:
                    application/json:
                        schema:
                            type: string
                            example: Password Changed
        security: []
    """
    identity = get_jwt_identity()
    return change_password_response(identity, request)
