from flask import request, Blueprint, render_template
import os
from manage import app

import batches.constants as batches_const
import constants as const
# from batches.views import (
#     login_response,
#     forgot_password_response,
#     reset_password_view,
#     reset_password_response,
# )


batches = Blueprint(
    "batches", __name__, template_folder="templates", static_folder="staticfiles"
)

#@batches.route("/get-batches")