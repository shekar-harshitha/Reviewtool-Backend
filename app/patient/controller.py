from flask import request, Blueprint
from flask_jwt_extended import jwt_required
from patient.views import add_patient_data
from patient.views import signed_url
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


@patient.route('/getPdf/<patient_id>', methods=['GET'])
@jwt_required
def get_signed_url(patient_id):
    """
    API Call to get signed url for medical chart PDF
    """
    return signed_url(patient_id)

