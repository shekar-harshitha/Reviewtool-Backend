from flask import request, Blueprint
import constants as const
from patient.views import add_patient_data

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