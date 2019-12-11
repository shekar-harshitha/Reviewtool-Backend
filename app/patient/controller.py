from flask import request, Blueprint
from patient.views import add_patient_data ,get_page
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