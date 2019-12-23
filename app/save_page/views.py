import json
from datetime import datetime, timedelta
from bson.objectid import ObjectId
from flask import jsonify, make_response
from flask_api import status
from constants import *
from save_page.constants import *
from manage import app
import save_page.models as models
from nlp.parser import parse_xml_codes
import nlp.constants as nlp_constants
from encounter.views import initialize_encounter
# from encounter.views import add_date_of_service
import encounter.constants as encounter_constants
# from icd.views import add_page_codes
# from patient.views import add_patient_name
# from patient.views import add_dob
from logger import SavePageLogger as logger


def save_page_data(request):
    """
    This function will verify and add new page data to page and patient
    collection while maintaining the edit history.

    :param request: params to add
    :return: JSON
    """
    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    try:
        page_number = payload[PAGE_NUMBER]
        patient_id = payload[PATIENT_ID]
        year = payload[YEAR]
        time_stamp = payload[TIME_STAMP]
        page_text = payload[PAGE_TEXT]
    except Exception as e:
        logger.error(str(e) + NOT_FOUND)
        return make_response(
            {ERROR: str(e) + NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    # check if the patient entry exist
    try:
        patient_object_id = ObjectId(patient_id)
    except Exception as e:
        logger.error("Invalid Patient ID provided.")
        return PATIENT_ATTRIBUTES_INVALID

    is_patient = check_patient_reference(patient_object_id)
    if not is_patient:
        logger.error("Invalid attribute: " + patient_id)
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_404_NOT_FOUND)

    # get current page id
    current_page_id = get_current_page_id(patient_object_id, page_number)
    if not current_page_id:
        logger.error("Invalid attribute: " + str(page_number))
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_400_BAD_REQUEST)

    # add page data to page collection
    page_object_id = add_page(datetime.now(), patient_object_id, page_text)
    if not page_object_id:
        logger.error("Invalid attributes")
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_400_BAD_REQUEST)

    query_update_page_id = update_page_id(patient_object_id, current_page_id,
                                          page_object_id, time_stamp)

    invoke_parser(patient_object_id, page_object_id, page_number, page_text)

    if not query_update_page_id:
        logger.error("Update Error")
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_400_BAD_REQUEST)
    return jsonify(SUCCESS_MESSAGE), status.HTTP_200_OK


def invoke_parser(patient_object_id, page_object_id, page_number, page_text):
    # Parsing XML page text.
    if PAGE_TEXT:
        dos_boundary_dict, patient_info_dict = parse_xml_codes(page_text)
    else:
        logger.warning("Page " + str(page_number) + " is empty.")

    class MockRequest:
        def __init__(self, dos_boundary_id, start_page_id):
            self.data = json.dumps({
                encounter_constants.DOS_BOUNDARY_ID: dos_boundary_id,
                encounter_constants.START_PAGE_ID: start_page_id
            })


    for dos_boundary_id in dos_boundary_dict.keys():
        mock_request  = MockRequest(dos_boundary_id, page_object_id)
        encounter_object_id = initialize_encounter(
            mock_request,
            patient_object_id
        )
        print(encounter_object_id)
        if not encounter_object_id:
            logger.error("Initialize enconter failed")

        # dos_dict = {
        #     'dos': dos_boundary_dict[dos_boundary_id]
        #     .pop([nlp_constants.DOS_TAG])
        # }
        # add_date_of_service(
        #     patient_object_id,
        #     page_object_id,
        #     dos_dict
        # )
        # add_page_codes(encounter_oject_id, dos_boundary_dict[dos_boundary_id])
        # pat_name_dict = {
        #     PATIENT_NAME: patient_info_dict[nlp_constants.PATIENT_NAME_TAG]
        # }
        # add_patient_name(patient_object_id, pat_name_dict)
        # dob_dict = {
        #     nlp_constants.DOB_TAG: patient_info_dict[nlp_constants.DOB_TAG]
        # }
        # add_dob(patient_object_id, dob_dict)

    return 'Tags parsing operation successful.'


def check_patient_reference(patient_id):
    """
    This function will check whether patient collection have an entry against
    provided patient object id

    :param patient_id: patient collection object id
    :return: bool
    """

    is_patient = models.is_patient(
        {MONGO_ID: patient_id}
    )
    if not is_patient:
        return False
    return True


def add_page(time_stamp, patient_id, page_text):
    """
    This function adds page data to page collection


    :param time_stamp: current data_time when the entry is added
    :param patient_id: this is the patient's collection object id
    :param page_text: content of page
    :return: page_id or false
    """
    page_object_id = models.add_page_data(
        {
            TIME_STAMP: time_stamp,
            PATIENT_ID: patient_id,
            CONTENT: page_text
        }
    )
    if not page_object_id:
        return False
    return page_object_id


def get_current_page_id(patient_object_id, page_number):
    """
    This will get the current page id for the given page number
    :param patient_object_id: patient's collection object id
    :param page_number: updated page number
    :return: current_page_id or false
    """
    pipeline = [
        {AGGREGATE_UNWIND: AGGREGATE_RECORD_CONTENT},
        {AGGREGATE_MATCH: {MONGO_ID: patient_object_id,
                           RECORD_CONTENT_PAGE: page_number}},
        {
            AGGREGATE_PROJECT: {
                PAGE_ID: AGGREGATE_RECORD_PAGE_ID
            }
        }
    ]

    current_page_id = models.get_current_page_id(pipeline)
    if not current_page_id:
        return False
    return current_page_id[INDEX][PAGE_ID]


def update_page_id(patient_object_id, current_page_id, new_page_id, time_stamp):
    """
    This will update the current page id to new page id in recordContent and
    add a new entry to edit history in patient collection
    :param time_stamp: time_stamp to add with entry
    :param patient_object_id: the object id of patient object in
    Patient Collection
    :param current_page_id: the current pageId in recordContent in Patient
    Collection
    :param new_page_id: the object id of the new page added into
    the Page collection
    :return: bool
    """
    update_page_id_edit_history = \
        models.update_page_id(patient_object_id, current_page_id,
                              new_page_id, time_stamp)
    if not update_page_id_edit_history:
        return False
    return True
