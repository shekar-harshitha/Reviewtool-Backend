from flask import request, Blueprint
from flask_jwt_extended import jwt_required
import constants as microservice_constants
from manage import app
from encounter.views import get_patient_encounters, initialize_encounter, update_encounter_end_position, get_encounter_attestations
import encounter.constants as app_constants
from encounter.views import update_attestation_view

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

    
@encounter.route("/get/<patient_id>", methods=[microservice_constants.GET])
@jwt_required
def get_encounters(patient_id):
    """
    API Call to get encounters of a patient
    """
    return get_patient_encounters(patient_id)


@encounter.route('/update/<patient_object_id>/<encounter_object_id>',
                 methods=[microservice_constants.PUT])
def update_encounter_end_page(patient_object_id, encounter_object_id):
    """
    This API will upsert the end page id to encounter collection's position list
    :param patient_object_id: patient collection object id
    :param encounter_object_id: encounter collection object id
    :return: JSON
    """
    return update_encounter_end_position(request, patient_object_id,
                                         encounter_object_id)


#UPDTAE ATTESTATION

@encounter.route("update-attestation/<encounter_id>", methods=[microservice_constants.PATCH])
@jwt_required
def update_attestation(encounter_id):
    """
    API Call to update assignee for specific patient
    """
    
    return update_attestation_view(request, encounter_id)