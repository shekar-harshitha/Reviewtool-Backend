from flask import request, Blueprint
from patient.views import add_patient_data ,get_page
from flask_jwt_extended import jwt_required
from patient.views import add_patient_data
from patient.views import get_current_page_text
import constants as const

patient = Blueprint("patient", __name__)


@patient.route("/add-patient", methods=[const.PUT])
def add_patient():
    """
        This API will add patient data to patient collection and create its
        references
    
    Returns:
        JSON -- Patient Collection object ID
    """
    return add_patient_data(request)


@patient.route("/undo/<patientId>/<pageNumber>", methods=[const.GET])
def undo_page(patientId, pageNumber):
    """
    This api will retrun the previous pages on the basis of  `patient_id` and `page number`
    """
    print(type(patientId))
    print(type(pageNumber))

    
    return get_page(request, patientId, pageNumber)
@patient.route("/get-page/<patient_id>/<page_number>", methods=[const.GET])
@jwt_required
def get_text(patient_id, page_number):
    """
    This API will return the text from page collection for given patient id and page number
    :param patient_id:
    :param page_number:
    :return: JSON
    """
    return get_current_page_text(patient_id, page_number)
