from flask import request, Blueprint
from patient.views import add_patient_data, get_page, make_report
from flask_jwt_extended import jwt_required
from patient.views import add_patient_data, get_current_page_text, signed_url, get_all_pages_text
import constants as const
from patient.views import ocr_status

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


@patient.route("/undo/<patient_id>/<page_number>", methods=[const.GET])
@jwt_required
def undo_page(patient_id, page_number):
    """
    This api  will retrun the previous pages on the basis of  `patient_id` and `page number`
    """

    return get_page(request, patient_id, int(page_number))


@patient.route("/get-pages/<patient_id>", methods=[const.GET])
@jwt_required
def get_pages(patient_id):
    """
    This API will return the text from all pages collection for given patient id
    :param page_number:
    :return: JSON
    """
    return get_all_pages_text(patient_id)


@patient.route("/get-page-text/<patient_id>/<page_number>", methods=[const.GET])
@jwt_required
def get_text(patient_id, page_number):
    """
    This API will return the text from page collection for given patient id and page number
    :param patient_id:
    :param page_number:
    :return: JSON
    """
    return get_current_page_text(patient_id, int(page_number))


# Get page text without token
@patient.route("/get-page-text/<patient_id>/<page_number>", methods=[const.GET])
def get_patient_page_text(patient_id, page_number):
    """
    This API will return the text from page collection for given patient id and page number
    :param patient_id:
    :param page_number:
    :return: JSON
    """
    return get_current_page_text(patient_id, int(page_number))


@patient.route('/get-pdf/<patient_id>', methods=['GET'])
@jwt_required
def get_signed_url(patient_id):
    """
    API Call to get signed url for medical chart PDF
    :param patient_id: value for patient's object id
    :return: response in JSON
    """
    return signed_url(patient_id)


@patient.route('/ocr-status/<file_name>/<year>', methods=['GET'])
def check_ocr_status(file_name, year):
    """
    API Call to check if file with the given year exist
    in `patient` collection
    :return: response in JSON
    """
    return ocr_status(file_name, int(year))


@patient.route('/generate-report/<patient_id>', methods=['GET'])
@jwt_required
def genarate_report(patient_id):
    """
    API Call to check if file with the given year exist
    in `patient` collection
    :return: response in JSON
    """
    return make_report(patient_id)
