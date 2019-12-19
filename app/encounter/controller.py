from flask import request, Blueprint
from flask_jwt_extended import jwt_required
import constants as microservice_constants
from manage import app
from encounter.views import get_patient_encounters, initialize_encounter
import encounter.constants as app_constants


encounter = Blueprint(app_constants.BLUEPRINT_NAME, __name__)


@encounter.route('/add/<patient_object_id>',
                 methods=[microservice_constants.PUT])
def add_encounter(patient_object_id):
    """
    This API will add encounter in encounter collection with the given dos
    boundary id and startPageId
    :param patient_object_id: this is patient object id which is referenced
    in encounter collection
    :return: JSON
    """
    return initialize_encounter(request, patient_object_id)


@encounter.route("/get/<patient_id>", methods=[microservice_constants.GET])
@jwt_required
def get_encounters(patient_id):
    """
    API Call to get encounters of a patient
    """
    return get_patient_encounters(patient_id)

