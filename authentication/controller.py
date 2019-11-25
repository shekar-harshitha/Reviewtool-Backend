from flask import request

import constants as const
from authentication.decorators import token_required
from manage import app
from authentication.views import get_users_helper, login_helper, logout_helper


@app.route('/login', methods=[const.POST])
def login():
    return login_helper(request)


@app.route('/getUsers', methods=[const.GET])
@token_required
def get_users():
    return get_users_helper()


@app.route('/logout', methods=[const.POST])
def logout():
    return logout_helper(request)


