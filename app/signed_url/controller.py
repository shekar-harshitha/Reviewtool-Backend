from flask import Blueprint
from flask_jwt_extended import jwt_required

from signed_url.views import signed_url

patient = Blueprint("patient", __name__)


@patient.route('/getPdf/<patient_id>', methods=['GET'])
@jwt_required
def get_signed_url(patient_id):
    """
    API Call to get signed url for medical chart PDF
    """
    return signed_url(patient_id)

