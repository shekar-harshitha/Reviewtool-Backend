from flask import request, Blueprint
from flask_jwt_extended import jwt_required

from icd.views import add_icd_codes
import constants as microservice_constants
import icd.constants as app_constants

icd = Blueprint(app_constants.BLUEPRINT_NAME, __name__)


@jwt_required
@icd.route("/add/<encounter_id>", methods=[microservice_constants.POST])
def add_icd(encounter_id):
    """
    This method adds an ICD code object in the specified encounter object
    :param encounter_id:
    :return: json, status_code
    """
    return add_icd_codes(encounter_id, request)
