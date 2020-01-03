from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as microservice_constants
from nlp.views import add_nlp_data

nlp = Blueprint("nlp", __name__)


@nlp.route("/nlp-data/<patient_id>/", methods=[microservice_constants.PUT])
def add_page(patient_id):
    """
    This API will save the nlp data in pateint collection
    :param patient_id: patient object id
    :return: JSON
    """
    return add_nlp_data(request, patient_id)
