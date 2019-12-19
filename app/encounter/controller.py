from flask import request, Blueprint
from flask_jwt_extended import jwt_required
import constants as microservice_constants
import encounter.constants as app_constants
from encounter.views import initialize_encounter
from encounter.views import get_encounter_attestations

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


@encounter.route('/attestations/<encounter_id>',
                 methods=[microservice_constants.GET])
@jwt_required
def get_attestations(encounter_id):
    """
    This API will retrieve encounter attestations
    :param encounter_id: this is encounter object id of a document
    in encounter collection
    :return: JSON
    """
    return get_encounter_attestations(encounter_id)