import json
import xml.etree.ElementTree as etree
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
import encounter.constants as encounter_constants
from icd.views import add_icd_codes, get_icd_codes, delete_icd_code
import icd.constants as icd_constants
from logger import SavePageLogger as logger
from nlp.models import update_page_positions
from local_metadata.views import getConfigurations,\
    update_local_metadata_with_service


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

    # sync local metadata
    patient_entry = get_patient_entry(patient_object_id)
    try:
        localMetadataID = patient_entry[LOCAL_METADATA_KEY]
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(LOCAL_METADATA_ATTRIBUTE_NOT_FOUND,
                             status.HTTP_404_NOT_FOUND)

    configs, version = getConfigurations(
        REVIEW_TOOL_CONFIGURATION_SERVICE_NAME)

    update_local_metadata_with_service(REVIEW_TOOL_CONFIGURATION_SERVICE_NAME,
                                        configs, localMetadataID, version)

    # get current page id
    current_page_id = get_current_page_id(patient_object_id, int(page_number))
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

    query_update_page_id = update_page_id(patient_object_id,
                                          current_page_id,
                                          page_object_id,
                                          datetime.now())
    if not query_update_page_id:
        logger.error("Update Error")
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_400_BAD_REQUEST)

    # try:
    #     dos_boundary_dict, patient_info_dict, providers_dict = invoke_parser(
    #         page_text, int(page_number)
    #     )
    #
    #     if dos_boundary_dict:
    #         _ = process_encounters(
    #             patient_object_id,
    #             page_object_id,
    #             int(page_number),
    #             dos_boundary_dict,
    #             patient_info_dict,
    #             providers_dict
    #         )
    #
    # except etree.ParseError as e:
    #     logger.error(e)
    pages_updated = update_page_positions(patient_object_id,
                                          current_page_id,
                                          page_object_id, logger)
    if not pages_updated:
        logger.error(ERROR_LOGGER_MESSAGE_POSITIONS_LIST)
        return make_response(
            {
                MESSAGE:
                    ERROR_LOGGER_MESSAGE_POSITIONS_LIST
            },
            status.HTTP_400_BAD_REQUEST)

    return jsonify({"message": str(page_object_id)}), status.HTTP_200_OK


def get_patient_entry(patient_object_id):
    """
    This will return localMetadataID from patient entry
    :param patient_object_id:
    :return:
    """
    patient_entry = models.is_patient(patient_object_id)
    return patient_entry


def invoke_parser(page_text, page_number):
    # Parsing XML page text.
    if page_text:
        return parse_xml_codes(page_text)
    else:
        logger.warning("Page " + str(page_number) + " is empty.")
        return {}, {}, {}


def get_mock_request():
    class MockRequest:
        """
        This class is used to mock flask request.
        """

        def dos_json(self, dos_boundary_id, start_page_id):
            self.data = json.dumps({
                encounter_constants.DOS_BOUNDARY_ID: dos_boundary_id,
                encounter_constants.START_PAGE_ID: str(start_page_id)
            })

        def codes_json(self, codes):
            self.data = json.dumps(codes)

        def end_page_json(self, end_page_id):
            self.data = json.dumps({
                encounter_constants.END_PAGE_ID: str(end_page_id)
            })

        def empty_json(self):
            self.data = json.dumps({})

    return MockRequest()


def resolve_tags_per_page(encounter_object_id: ObjectId):
    """
    Takes encounter object id and resolves tags for patname, procred, dos,
    and dob.

    :param encounter_object_id: Encounter Document Id
    :type encounter_object_id: ObjectId
    """
    from encounter.models import find_encounter
    from encounter.views import add_dob, add_dos_value, add_patient_name, \
        add_provider

    logger.info(FINDING_ENCOUNTER)
    encounter = find_encounter(encounter_object_id, None)
    logger.info(RETRIEVING_TAGS_PER_PAGE)
    tags_per_page = encounter[encounter_constants.TAGS_PER_PAGE]

    logger.info(SORTING_PAGES)
    pages = [int(key) for key in tags_per_page.keys()]
    pages.sort()

    patname_found = dos_found = provider_found = dob_found = False

    patient_name = ''
    dob = ''
    provider_cred = ''
    dos = ''

    logger.info(LOOPING_PAGES)
    for page in pages:
        page_tags = tags_per_page[str(page)]

        if not patname_found and encounter_constants.PATIENT_NAME in page_tags:
            patient_name = page_tags[encounter_constants.PATIENT_NAME]
            patname_found = True
            logger.info(PATNAME_FOUND)

        if not dob_found and encounter_constants.DOB in page_tags:
            dob = page_tags[encounter_constants.DOB]
            dob_found = True
            logger.info(DOB_FOUND)

        if not provider_found and encounter_constants.PROVIDER_CRED in page_tags:
            provider_cred = page_tags[encounter_constants.PROVIDER_CRED]
            provider_found = True
            logger.info(PROVIDER_FOUND)

        if not dos_found and encounter_constants.DOS in page_tags:
            dos = page_tags[encounter_constants.DOS]
            dos_found = True
            logger.info(DOS_FOUND)

        if patname_found and dos_found and provider_found and dob_found:
            logger.info(ALL_FOUND)
            break

    _ = add_patient_name(ObjectId(encounter_object_id), patient_name)
    logger.info(ADDED_PATIENT_NAME)

    _ = add_dob(ObjectId(encounter_object_id), dob)
    logger.info(ADDED_PATIENT_DOB)

    _ = add_provider(ObjectId(encounter_object_id), provider_cred)
    logger.info(ADDED_PROVIDER)

    _ = add_dos_value(dos, ObjectId(encounter_object_id))
    logger.info(ADDED_DOS_VALUE)


def process_encounters(patient_object_id, page_object_id, page_number,
                       dos_boundary_dict, patient_info_dict, providers_dict):
    # Avoiding circular imports.
    from encounter.views import initialize_encounter, add_tags_per_page, \
        update_encounter_end_position, check_encounter_reference

    # List of encounters created.
    encounters_list = []

    # Looping through dos boundary ids.
    for dos_boundary_id in dos_boundary_dict.keys():
        # Intializing encounter.
        dos_mock_request = get_mock_request()
        dos_mock_request.dos_json(dos_boundary_id, page_object_id)
        encounter_object_response, _ = initialize_encounter(
            dos_mock_request,
            patient_object_id
        )
        logger.info(ENCOUNTER_INITIALIZED)
        encounter_object_dict = json.loads(encounter_object_response.data)
        encounter_object_id = encounter_object_dict[encounter_constants
                                                    .ENCOUNTER_ID]

        logger.info(ENCOUNTER_REFERENCE_CHECK)
        encounter_reference = check_encounter_reference(
            int(dos_boundary_id),
            ObjectId(patient_object_id)
        )

        if not encounter_object_id:
            logger.error(ENCOUNTER_INIT_FAILED)
            continue

        encounters_list.append({
            encounter_constants.DOS_BOUNDARY_ID: dos_boundary_id,
            ENCOUNTER_ID: str(encounter_object_id)
        })

        # Updating end position page.
        if encounter_constants.END_PAGE_ID in encounter_reference[
                                               encounter_constants
                                               .POSITIONS_LIST]:
            max_page = models.get_max_page_number(
                encounter_reference[encounter_constants
                                    .POSITIONS_LIST][encounter_constants
                                                     .END_PAGE_ID]
            )

        if (encounter_constants.END_PAGE_ID not in encounter_reference[
                encounter_constants
                .POSITIONS_LIST]) or (page_number >= max_page):
            end_page_request = get_mock_request()
            end_page_request.end_page_json(page_object_id)
            _ = update_encounter_end_position(end_page_request,
                                              encounter_object_id)
            logger.info(POSTITION_END_PAGE_UPDATED)
        else:
            logger.info(POSTITION_END_PAGE_ALREADY_EXISTS)

        tags = {}

        # Adding dos value to encounter.
        if nlp_constants.XmlTags.DOS_TAG.value in dos_boundary_dict[
            dos_boundary_id]:  # noqa
            dos = dos_boundary_dict[dos_boundary_id][nlp_constants
                                                     .XmlTags
                                                     .DOS_TAG
                                                     .value]
            tags[encounter_constants.DOS] = dos

        # Getting ICD codes.
        get_icds_response = get_icd_codes(encounter_object_id)
        icd_codes = get_icds_response.get_json()
        logger.info(GETTING_ICD_CODES)

        # Looping through ICD codes for soft deletion.
        for icd in icd_codes[icd_constants.ICDS]:
            if PAGE_NUMBER in icd:
                if int(icd[PAGE_NUMBER]) == int(page_number):
                    icd_object_id = icd[ICD_ID]
                    delete_request = get_mock_request()
                    delete_request.empty_json()
                    delete_icd_code(encounter_object_id,
                                    icd_object_id,
                                    delete_request)
                    logger.info(SOFT_DELETING_ICDS + str(icd_object_id))

        # Adding codes to the encounter.
        if nlp_constants.XmlTags.CODE_TAG.value in dos_boundary_dict[
            dos_boundary_id]:  # noqa
            logger.info(ADDED_CODE_VALUES)
            codes = dos_boundary_dict[dos_boundary_id][nlp_constants
                                                       .XmlTags
                                                       .CODE_TAG
                                                       .value]
            for code in codes:
                codes_mock_request = get_mock_request()
                code.update({PAGE_NUMBER: int(page_number)})
                codes_mock_request.codes_json(code)
                add_icd_codes(encounter_object_id, codes_mock_request)

        # Adding patient name.
        patient_in_dosboundary = patient_info_dict[dos_boundary_id]
        if nlp_constants.XmlTags.PATIENT_NAME_TAG.value in patient_in_dosboundary: # noqa
            patname = patient_in_dosboundary[nlp_constants
                                             .XmlTags
                                             .PATIENT_NAME_TAG
                                             .value]
            tags[encounter_constants.PATIENT_NAME] = patname

        # Adding patient dob.
        if nlp_constants.XmlTags.DOB_TAG.value in patient_in_dosboundary:
            dob = patient_in_dosboundary[nlp_constants.XmlTags.DOB_TAG
                                         .value]
            tags[encounter_constants.DOB] = dob

        # Add provider.
        if nlp_constants.XmlTags.PROVIDER_TAG.value in providers_dict[dos_boundary_id]: # noqa
            provder_in_dos_boundary = providers_dict[dos_boundary_id]
            procred = provder_in_dos_boundary[nlp_constants
                                              .XmlTags
                                              .PROVIDER_TAG
                                              .value]

            tags[encounter_constants.PROVIDER_CRED] = procred

        _ = add_tags_per_page(ObjectId(encounter_object_id),
                              page_number, tags)
        _ = resolve_tags_per_page(ObjectId(encounter_object_id))

    return encounters_list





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


def get_current_page_id(medical_record_id: ObjectId, page_number: int) -> ObjectId or False:
    """
    This will get the current page id for the given MedicalRecord's page number
    Args:
        medical_record_id: MedicalRecord id
        page_number: page number on of a MedicalRecord

    Returns:
        ObjectId - pageId
        False - the MedicalRecord id and page number dont exist.
    """
    pipeline = [
        {AGGREGATE_UNWIND: AGGREGATE_RECORD_CONTENT},
        {AGGREGATE_MATCH: {MONGO_ID: medical_record_id,
                           RECORD_CONTENT_PAGE: int(page_number)}},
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
