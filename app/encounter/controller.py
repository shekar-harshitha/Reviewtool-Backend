from flask import request, Blueprint
import constants as microservice_constants
import encounter.constants as app_constants
from encounter.models import initialize_encounter

encounter = Blueprint(app_constants.BLUEPRINT_NAME, __name__)

@encounter.route('/encounter/add/<patient_object_id>',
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
