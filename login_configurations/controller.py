from flask import request

import constants as const
from login_configurations.decorators import token_required
from manage import app
from login_configurations.views import login_configurations


@app.route('/getLoginConfigurations/<user_id>', methods=['GET'])
#@token_required
def get_login_configurations(user_id):
    return login_configurations(user_id)
