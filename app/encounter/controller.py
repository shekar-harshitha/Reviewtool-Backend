from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as const
from manage import app
from encounter.views import get_patient_encounters

encounters = Blueprint("encounters", __name__)


@encounters.route("/get/<patient_id>", methods=[const.GET])
#@jwt_required
def get_encounters(patient_id):
    """
    API Call to get encounters of a patient
    """
    return get_patient_encounters(patient_id)
