from flask import request, Blueprint
from ocr.views import add_ocr_patient_data
import constants as const

ocr = Blueprint("ocr", __name__)


@ocr.route("/add-ocr-patient/<patient_id>", methods=[const.PUT])
def add_ocr_patient(patient_id):
    """
    This API will add the patient's information in patient collection
    :param patient_id: patient's collection object id
    :return: JSON
    """
    return add_ocr_patient_data(request, patient_id)
