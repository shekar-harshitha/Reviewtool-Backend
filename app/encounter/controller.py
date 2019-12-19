from flask import request, Blueprint
import constants as microservice_constants
import encounter.constants as app_constants
from encounter.views import initialize_encounter, get_last_dos_boundary

encounter = Blueprint(app_constants.BLUEPRINT_NAME, __name__)


@encounter.route("/add/<patient_object_id>", methods=[microservice_constants.PUT])
def add_encounter(patient_object_id):
    """
    This API will add encounter in encounter collection with the given dos
    boundary id and startPageId
    :param patient_object_id: this is patient object id which is referenced
    in encounter collection
    :return: JSON
    """
    return initialize_encounter(request, patient_object_id)


@encounter.route("/last/<patient_object_id>", methods=[microservice_constants.GET])
def get_encounters_last_dos_boundary(patient_object_id):
    """
    This API will get max dos_boundary_id from encounter collection against
    the provided PatientObjectId.
    :param patient_object_id: this is patient object id which is referenced
    in encounter collection
    :return: Response
    """
    return get_last_dos_boundary(patient_object_id)
