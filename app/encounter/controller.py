from flask import request, Blueprint
import constants as microservice_constants
import encounter.constants as app_constants
from flask_jwt_extended import jwt_required
from encounter.views import initialize_encounter, update_encounter_end_position, deletion_encounter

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

@encounter.route('/delete/<encounter_id>/<encounter_icd_id>',
                 methods=[microservice_constants.PATCH])
@jwt_required
def delete_encounter(encounter_id, encounter_icd_id):
    """
    This API will Soft delete encounter_icd_id entry from encounter collection.
    :param encounter_id: this is encounter object id which is referenced
    in encounter collection
    :param encounter_icd_id: this is encounter icd object id which is referenced
    in encounter collection
    :return: JSON
    """
    
    return deletion_encounter(encounter_id, encounter_icd_id)
