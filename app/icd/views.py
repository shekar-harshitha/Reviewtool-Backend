"""
This view is for ICD related APIs
"""

import json
from flask_api import status
from flask import make_response, jsonify
from bson import ObjectId
from datetime import datetime

import icd.constants as app_constants
import icd.models as models
import constants as microservice_constants
from logger import ICDLogger as logger
from nlp.models import update_page_positions


def get_current_page_id(patient_object_id, page_number):
    """
    This will get the current page id for the given page number
    :param patient_object_id: patient's collection object id
    :param page_number: updated page number
    :return: current_page_id or false
    """
    pipeline = [
        {
            microservice_constants.AGGREGATE_UNWIND:
                microservice_constants.AGGREGATE_RECORD_CONTENT
        },
        {
            microservice_constants.AGGREGATE_MATCH:
                {
                    microservice_constants.MONGO_ID:
                        patient_object_id,
                    microservice_constants.RECORD_CONTENT_PAGE:
                        int(page_number)
                }
        },
        {
            microservice_constants.AGGREGATE_PROJECT:
                {
                    microservice_constants.PAGE_ID:
                        microservice_constants.AGGREGATE_RECORD_PAGE_ID
                }
        }
    ]

    current_page_id = models.get_current_page_id(pipeline)
    if not current_page_id:
        return None
    return current_page_id[microservice_constants.INDEX][
        microservice_constants.PAGE_ID]


def check_patient_reference(patient_id):
    """
    This function will check whether patient collection have an entry against
    provided patient object id

    :param patient_id: patient collection object id
    :return: bool
    """

    is_patient = models.is_patient(
        {
            microservice_constants.MONGO_ID: patient_id
        }
    )
    if not is_patient:
        return False
    return True


def check_add_page_request_error(request):
    """
    This method will verify payload for add page.
    :param request: request object
    :return: bool; request is error free or not, bool; need to add page or not
    api_response if any
    """

    try:
        payload = json.loads(request.data)
        page_number = payload[microservice_constants.PAGE_NUMBER]
        patient_id = payload[microservice_constants.PATIENT_ID]
        payload[microservice_constants.PAGE_TEXT]
    except Exception:
        return True, False, None

    if page_number == "" or patient_id == "":
        return True, False, None

    # check if the patientId is valid
    if object_id_validation(patient_id):
        patient_object_id = ObjectId(patient_id)
    else:
        logger.error(microservice_constants.PATIENT_ID_INVALID)
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.PATIENT_ID_INVALID
            }
        ), status.HTTP_400_BAD_REQUEST

        return False, False, api_response

    # check if the patientId exists
    is_patient = check_patient_reference(patient_object_id)
    if not is_patient:
        logger.error(microservice_constants.PATIENT_ID_NON_EXISTENT)
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.PATIENT_ID_NON_EXISTENT
            }
            , status.HTTP_400_BAD_REQUEST)

        return False, False, api_response

    # get current page id
    current_page_id = get_current_page_id(patient_object_id, int(page_number))
    if not current_page_id:
        logger.error(
            microservice_constants.PAGE_NUMBER_NON_EXISTENT + str(page_number))
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.PAGE_NUMBER_NON_EXISTENT
            }
            , status.HTTP_400_BAD_REQUEST)
        return False, False, api_response

    return True, True, None


def add_page(payload):
    """
    This method will add new page data to page and patient
    collection while maintaining the edit history.
    :param payload: data received in request
    :return: bool; page is added or not, api_response if any
    """

    page_number = payload[microservice_constants.PAGE_NUMBER]
    patient_id = payload[microservice_constants.PATIENT_ID]
    page_text = payload[microservice_constants.PAGE_TEXT]
    patient_object_id = ObjectId(patient_id)

    # get current page id
    current_page_id = get_current_page_id(patient_object_id, int(page_number))
    # add page data to page collection
    page_object_id = models.add_page_data(
        {
            microservice_constants.TIME_STAMP: datetime.now(),
            microservice_constants.PATIENT_ID: patient_object_id,
            microservice_constants.CONTENT: page_text
        }
    )
    if not page_object_id:
        return microservice_constants.ONE

    # update pageId
    update_page_id_edit_history = models.update_page_id(
        patient_object_id,
        current_page_id,
        page_object_id,
        datetime.now()
    )
    if not update_page_id_edit_history:
        return microservice_constants.TWO

    pages_updated = update_page_positions(patient_object_id,
                                          current_page_id,
                                          page_object_id, logger)
    if not pages_updated:
        return app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST

    return microservice_constants.ZERO


def payload_validation(payload):
    """
    This method validates the presence of icd in payload
    :param payload: dict contains the request data
    :return: bool
    """
    try:
        if app_constants.CONFIDENCE not in payload:
            payload[app_constants.CONFIDENCE] = app_constants.DEFAULT_CONFIDENCE
        if payload[app_constants.ICD]:
            return True
    except Exception as identifier:
        logger.error(str(identifier))

    return False


def object_id_validation(object_id):
    """
    This method validates the object_id passed is a valid object_id
    :param object_id: value for ObjectID of encounter_id
    :return: bool
    """
    try:
        ObjectId(object_id)
    except Exception as identifier:
        logger.error(str(identifier))
        return False
    return True


def check_add_icd_request_error(encounter_id, payload):
    """
    This method receives the request data and encounter_id, and validates them via the used methods
    :param encounter_id: value for objectId of encounter_id
    :param payload: dict contains the request data
    :return: bool and api response
    """

    if not object_id_validation(encounter_id):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_ENCOUNTER_ID
            }
            , status.HTTP_400_BAD_REQUEST)

        return False, api_response

    if not payload_validation(payload):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.ICD_MISSING_PAYLOAD
            }
            , status.HTTP_400_BAD_REQUEST)

        return False, api_response

    return True, None


def make_request_data_json(request):
    """
    This method receives the request and loads the json
    :param request: flask request
    :return: dict
    """

    try:
        return json.loads(request.data), None
    except Exception as identifier:
        logger.error(str(identifier))
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.REQUEST_DATA_INVALID
            }
            , status.HTTP_400_BAD_REQUEST)
        return None, api_response


def remove_extra_attibutes_from_payload(payload):
    new_payload = dict(payload)

    if microservice_constants.PATIENT_ID in new_payload:
        del new_payload[microservice_constants.PATIENT_ID]
    if microservice_constants.PAGE_TEXT in new_payload:
        del new_payload[microservice_constants.PAGE_TEXT]
    if microservice_constants.PAGE_NUMBER in new_payload:
        if new_payload[microservice_constants.PAGE_NUMBER] == "":
            del new_payload[microservice_constants.PAGE_NUMBER]
        else:
            new_payload[microservice_constants.PAGE_NUMBER] = int(new_payload[microservice_constants.PAGE_NUMBER])

    return new_payload


def add_icd_code_create_response(payload, encounter_id):
    """
    This method receives the request data and encounter_id to put into db
    and returns the appropriate response
    :param payload: dict contains the request data
    :param encounter_id: value for objectId of encounter_id
    :return: json and status_code
    """

    payload[microservice_constants.MONGO_ID] = ObjectId()

    new_payload = remove_extra_attibutes_from_payload(payload)

    update_response = models.add_icd_code(ObjectId(encounter_id), new_payload)

    if update_response == microservice_constants.ONE:
        return make_response(
            {
                microservice_constants.MESSAGE: app_constants.ICD_CODE_ADDED,
                microservice_constants.ICD_ID: str(
                    payload[microservice_constants.MONGO_ID])
            }
            , status.HTTP_200_OK)

    if update_response == microservice_constants.TWO:
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.NOT_EXIST_ENCOUNTER_ID
            }
            , status.HTTP_404_NOT_FOUND)

    return make_response(
        {
            microservice_constants.MESSAGE: app_constants.UNABLE_TO_ADD_ICD
        }
        , status.HTTP_500_INTERNAL_SERVER_ERROR)


def add_icd_codes(encounter_id, request):
    """
    This API appends the ICD code object sent in the request to the
    ICD array in the encounter collection
    :param encounter_id: value for objectId of encounter_id
    :param request: flask request object
    :return: json and status_code
    """

    try:
        payload, api_response = make_request_data_json(request)
        if payload:
            add_icd_request_true, api_response = check_add_icd_request_error(
                encounter_id, payload)
            if add_icd_request_true:
                add_page_request_true, add_page_flag, api_response = \
                    check_add_page_request_error(
                        request
                    )
                if add_page_request_true:
                    api_response = add_icd_code_create_response(payload,
                                                                encounter_id)
                    if add_page_flag:
                        page_added = add_page(payload)
                        if page_added == microservice_constants.ONE:
                            api_response = make_response(
                                {
                                    microservice_constants.MESSAGE:
                                        app_constants.ICD_ADDED_BUT_PAGE_NOT_ADDED
                                }
                                , status.HTTP_400_BAD_REQUEST)
                        if page_added == microservice_constants.TWO:
                            api_response = make_response(
                                {
                                    microservice_constants.MESSAGE:
                                        app_constants.ICD_ADDED_BUT_PAGE_HISTORY_NOT_UPDATED
                                }
                                , status.HTTP_400_BAD_REQUEST)
                        if page_added == \
                                app_constants. \
                                        ERROR_LOGGER_MESSAGE_POSITIONS_LIST:
                            logger.error(
                                app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST)
                            api_response = make_response(
                                {
                                    microservice_constants.MESSAGE:
                                        app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST
                                },
                                status.HTTP_400_BAD_REQUEST)

        return api_response
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INTERNAL_ERROR
            }
            , status.HTTP_500_INTERNAL_SERVER_ERROR)


def check_get_icd_request_error(encounter_id):
    """
    This method receives the encounter_id  and validates them via the used methods
    :param encounter_id: value for objectId of encounter_id
    :return: bool, json and status_code
    """
    if not object_id_validation(encounter_id):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_ENCOUNTER_ID
            }
            , status.HTTP_400_BAD_REQUEST)

        return False, api_response

    if not models.encounter_id_exists(ObjectId(encounter_id)):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.NOT_EXIST_ENCOUNTER_ID
            }
            , status.HTTP_404_NOT_FOUND)

        return False, api_response

    return True, None


def get_icd_codes(encounter_id):
    """
    This method returns all the ICD code objects for a given encounter_id
    :param encounter_id: value for objectId of encounter_id
    :return: json and status_code
    """
    try:
        request_true, api_response = check_get_icd_request_error(encounter_id)
        if request_true:
            icd_codes = models.get_icd_codes(ObjectId(encounter_id))
            return make_response(
                {
                    microservice_constants.MESSAGE: app_constants.ICD_CODES_GET_SUCCESS,
                    microservice_constants.ENCOUNTER_ID: encounter_id,
                    app_constants.ICDS: icd_codes

                }
                , status.HTTP_200_OK)
        return api_response
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INTERNAL_ERROR
            }
            , status.HTTP_500_INTERNAL_SERVER_ERROR)


def check_delete_icd_request_error(encounter_object_id, icd_code_object_id):
    """
    This method receives the encounter_id, icd_id  and validates them via the used methods
    :param encounter_object_id: str value for ObjectID of encounter
    :param icd_code_object_id: str value for ObjectID of icd
    :return: bool and api response
    """
    if not object_id_validation(encounter_object_id):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_ENCOUNTER_ID
            }
            , status.HTTP_400_BAD_REQUEST)

        return False, api_response

    if not object_id_validation(icd_code_object_id):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_ICD_ID
            }
            , status.HTTP_400_BAD_REQUEST)

        return False, api_response

    if not models.encounter_id_exists(ObjectId(encounter_object_id)):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.NOT_EXIST_ENCOUNTER_ID
            }
            , status.HTTP_404_NOT_FOUND)

        return False, api_response

    if not models.icd_id_exists(ObjectId(encounter_object_id),
                                ObjectId(icd_code_object_id)):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.NOT_EXIST_ICD_ID
            }
            , status.HTTP_404_NOT_FOUND)

        return False, api_response

    return True, None


def delete_icd_code(encounter_object_id, icd_code_object_id, request):
    """
    This method deletes the icd code object for the icd_code_object_id
    in the encounter object specified by the
    encounter_object_id
    :param encounter_object_id: str value for ObjectID of encounter
    :param icd_code_object_id: str value for ObjectID of icd
    :param request: request_object
    :return: json and status_code
    """

    try:
        delete_icd_request_true, api_response = check_delete_icd_request_error(
            encounter_object_id,
            icd_code_object_id
        )
        if delete_icd_request_true:
            add_page_request_true, add_page_flag, api_response = \
                check_add_page_request_error(
                    request
                )
            if add_page_request_true:
                deletion_success = models.soft_delete_icd_code(
                    ObjectId(encounter_object_id),
                    ObjectId(icd_code_object_id))
                if not deletion_success:
                    return make_response(
                        {
                            microservice_constants.MESSAGE: app_constants.UNABLE_TO_DELETE_ICD_CODE
                        }
                        , status.HTTP_500_INTERNAL_SERVER_ERROR)
                else:
                    api_response = make_response(
                        {
                            microservice_constants.MESSAGE: app_constants.ICD_CODE_DELETED
                        }
                        , status.HTTP_200_OK)
                    if add_page_flag:
                        page_added = add_page(json.loads(request.data))
                        if page_added == microservice_constants.ONE:
                            api_response = make_response(
                                {
                                    microservice_constants.MESSAGE:
                                        app_constants.ICD_DELETED_BUT_PAGE_NOT_ADDED
                                }
                                , status.HTTP_400_BAD_REQUEST)
                        if page_added == microservice_constants.TWO:
                            api_response = make_response(
                                {
                                    microservice_constants.MESSAGE:
                                        app_constants.ICD_DELETED_BUT_PAGE_HISTORY_NOT_UPDATED
                                }
                                , status.HTTP_400_BAD_REQUEST)
                        if page_added == \
                                app_constants. \
                                        ERROR_LOGGER_MESSAGE_POSITIONS_LIST:
                            logger.error(
                                app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST)
                            api_response = make_response(
                                {
                                    microservice_constants.MESSAGE:
                                        app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST
                                },
                                status.HTTP_400_BAD_REQUEST)

        return api_response
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INTERNAL_ERROR
            }
            , status.HTTP_500_INTERNAL_SERVER_ERROR)


def check_update_icd_request_error(encounter_object_id, icd_code_object_id,
                                   payload):
    """
    This method receives the encounter_id, icd_id and payload to validate them via the used methods
    :param encounter_object_id: value for objectId of encounter_id
    :param icd_code_object_id: value for objectId of icd_id
    :param payload: flask request data objecy
    :return: bool, json and status_code
    """
    if not object_id_validation(encounter_object_id):
        api_response = make_response(
            {
                microservice_constants.KEY_INVALID: microservice_constants.INVALID_ENCOUNTER_ID
            }
            , status.HTTP_400_BAD_REQUEST)

        return False, api_response

    if not object_id_validation(icd_code_object_id):
        api_response = make_response(
            {
                microservice_constants.KEY_INVALID: microservice_constants.INVALID_ICD_ID
            }
            , status.HTTP_400_BAD_REQUEST)

        return False, api_response

    if not models.encounter_id_exists(ObjectId(encounter_object_id)):
        api_response = make_response(
            {
                microservice_constants.KEY_NOT_FOUND: microservice_constants.NOT_EXIST_ENCOUNTER_ID
            }
            , status.HTTP_404_NOT_FOUND)

        return False, api_response

    if not models.icd_id_exists(ObjectId(encounter_object_id),
                                ObjectId(icd_code_object_id)):
        api_response = make_response(
            {
                microservice_constants.KEY_NOT_FOUND: microservice_constants.NOT_EXIST_ICD_ID
            }
            , status.HTTP_404_NOT_FOUND)

        return False, api_response

    if not payload_validation(payload):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.ICD_MISSING_PAYLOAD
            }
            , status.HTTP_400_BAD_REQUEST)

        return False, api_response

    return True, None


def update_icd_code(encounter_object_id, icd_code_object_id, request):
    """
    This method updates the icd code object for the icd_code_object_id
    in the encounter object specified by the encounter_object_id
    :param encounter_object_id: str value for ObjectID of encounter
    :param icd_code_object_id: str value for ObjectID of icd
    :param request: flask request object
    :return: json and status_code
    """

    try:
        payload, api_response = make_request_data_json(request)
        if payload:
            update_icd_request_true, api_response = check_update_icd_request_error(
                encounter_object_id,
                icd_code_object_id,
                payload
            )
            if update_icd_request_true:
                add_page_request_true, add_page_flag, api_response = \
                    check_add_page_request_error(
                        request
                    )
                if add_page_request_true:
                    update_success = models.update_icd_code(
                        ObjectId(encounter_object_id),
                        ObjectId(icd_code_object_id),
                        payload
                    )
                    if update_success:
                        api_response = make_response(
                            {
                                microservice_constants.ICD_ID: icd_code_object_id,
                                microservice_constants.MESSAGE: app_constants.ICD_CODE_UPDATED
                            }
                            , status.HTTP_200_OK)
                        if add_page_flag:
                            page_added = add_page(payload)
                            if page_added == microservice_constants.ONE:
                                api_response = make_response(
                                    {
                                        microservice_constants.MESSAGE:
                                            app_constants.ICD_UPDATED_BUT_PAGE_NOT_ADDED
                                    }
                                    , status.HTTP_400_BAD_REQUEST)
                            if page_added == microservice_constants.TWO:
                                api_response = make_response(
                                    {
                                        microservice_constants.MESSAGE:
                                            app_constants.ICD_UPDATED_BUT_PAGE_HISTORY_NOT_UPDATED
                                    }
                                    , status.HTTP_400_BAD_REQUEST)
                            if page_added == \
                                    app_constants. \
                                            ERROR_LOGGER_MESSAGE_POSITIONS_LIST:
                                logger.error(
                                    app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST)
                                api_response = make_response(
                                    {
                                        microservice_constants.MESSAGE:
                                            app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST
                                    }
                                    ,status.HTTP_400_BAD_REQUEST)

                    else:
                        api_response = make_response(
                            {
                                microservice_constants.UPDATE_ERROR:
                                    app_constants.UNABLE_TO_UPDATE_ICD_CODE
                            }
                            , status.HTTP_400_BAD_REQUEST)

        return api_response
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INTERNAL_ERROR
            }
            , status.HTTP_500_INTERNAL_SERVER_ERROR)


# UPDATE ICD CODE STATUS
def update_icd_code_status_view(request, encounter_id, icd_object_id):
    """
    This function updates icd code status in the document in encounters collection based on given encunterID and icdID.
    :param: request body, encounter_id, icd_object_id to filter
    :return: success or failure message
    """

    validate_object_id_response = validate_object_id(encounter_id,
                                                     microservice_constants.ENCOUNTER_COLLECTION)
    if validate_object_id_response != microservice_constants.VALID:
        return validate_object_id_response

    validate_object_id_response = validate_encounter_icd_object_id(encounter_id,
                                                                   icd_object_id,
                                                                   microservice_constants.ENCOUNTER_COLLECTION)
    if validate_object_id_response != microservice_constants.VALID:
        return validate_object_id_response

    if request.data == b"" or request.data == b"{}":
        logger.error(microservice_constants.REQUEST_BODY_EMPTY[
                         microservice_constants.MESSAGE])
        return make_response(microservice_constants.REQUEST_BODY_EMPTY,
                             status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)

    try:
        status_to_update = payload[app_constants.STATUS]

    except Exception as e:
        logger.error(str(e) + app_constants.NOT_FOUND)
        return make_response(
            {app_constants.ERROR: str(e) + app_constants.NOT_FOUND},
            status.HTTP_404_NOT_FOUND)

    validate_object_id_response = validate_object_id(status_to_update,
                                                     microservice_constants.STAGES_COLLECTION)
    if validate_object_id_response != microservice_constants.VALID:
        return validate_object_id_response

    if encounter_id == "" or icd_object_id == "" or status_to_update == "":
        logger.error(microservice_constants.PARAM_INVALID[
                         microservice_constants.MESSAGE])
        return make_response(microservice_constants.PARAM_INVALID,
                             status.HTTP_404_NOT_FOUND)

    updated_status = models.update_icd_code_status_model(
        {
            microservice_constants.MONGO_ID: ObjectId(encounter_id),
            app_constants.ICDS + "." + microservice_constants.MONGO_ID: ObjectId(
                icd_object_id)
        },
        {"$set": {app_constants.ICDS + ".$." + app_constants.STATUS: ObjectId(
            status_to_update)}}
    )

    if updated_status.raw_result['n'] == 0:
        logger.error(
            app_constants.ENCOUNTER_OR_ICD_INVALID[app_constants.ERROR_VALUE])
        return make_response(app_constants.ENCOUNTER_OR_ICD_INVALID,
                             status.HTTP_404_NOT_FOUND)

    logger.info(app_constants.ICD_CODE_STATUS_UPDATED_SUCCESSFULLY)

    return (
        jsonify({
            microservice_constants.MESSAGE: app_constants.ICD_CODE_STATUS_UPDATED_SUCCESSFULLY}),
        status.HTTP_200_OK
    )


# GET HCC AND RXHCC AGAINST AN ICD CODE AND DOS
def get_hcc_and_rxhcc_view(request):
    """
    This function gets the hcc and rxhcc updates icd code status in the document
    in encounters collection based on given encunterID and icdID.

    :param: request body, encounter_id, icd_object_id to filter
    :return: json and status code
    """
    try:
        icd = request.args.get('icd')
        dos = request.args.get('dos')

    except Exception as e:
        logger.error(str(e) + app_constants.NOT_FOUND)
        return make_response(
            {app_constants.ERROR: str(e) + app_constants.NOT_FOUND},
            status.HTTP_404_NOT_FOUND)

    if icd is None or dos is None or icd == "" or dos == "":
        logger.error(microservice_constants.PARAM_INVALID[
                         microservice_constants.MESSAGE])
        return make_response(microservice_constants.PARAM_INVALID,
                             status.HTTP_404_NOT_FOUND)

    try:
        month, day, year = dos.split("/")
    except Exception as e:
        logger.error(str(e) + app_constants.INVALID_DOS_FORMAT)
        return make_response(
            {app_constants.ERROR: app_constants.INVALID_DOS_FORMAT},
            status.HTTP_404_NOT_FOUND
        )

    if int(month) > 9:
        duration_to_filter = app_constants.FY + \
                             str(int(year) + 1)[2:] + \
                             app_constants.FY_OCT + \
                             year + \
                             app_constants.FY_SEP + \
                             str(int(year) + 1)
    else:
        duration_to_filter = app_constants.FY + \
                             year[2:] + \
                             app_constants.FY_OCT + \
                             str(int(year) - 1) + \
                             app_constants.FY_SEP + \
                             year

    required_data = models.get_hcc_and_rxhcc_model(
        {
            app_constants.ICD_CODE: str(icd).upper(),
            app_constants.DURATION: duration_to_filter
        },
        {app_constants.HCC_CODE: 1, app_constants.RXHCC_CODE: 1,
         microservice_constants.MONGO_ID: 0}
    )

    if not required_data:
        logger.error(app_constants.ICD_CODE_OR_DURATION_INVALID[
                         app_constants.ERROR_VALUE])
        return make_response(app_constants.ICD_CODE_OR_DURATION_INVALID,
                             status.HTTP_404_NOT_FOUND)

    hcc_code_list = []
    rxhcc_code_list = []

    for i in required_data:
        if i[app_constants.HCC_CODE] != "":
            for value in i[app_constants.HCC_CODE].split(','):
                hcc_code_list.append(str(value).replace(" ", ""))    
        if i[app_constants.RXHCC_CODE] != "":
            for value in i[app_constants.RXHCC_CODE].split(','):
                rxhcc_code_list.append(str(value).replace(" ", ""))

    # Removing duplicates from the lists
    hcc_code_list = list(set(hcc_code_list))
    rxhcc_code_list = list(set(rxhcc_code_list))

    # Extrction of required data and conversion to string
    hcc_code_list = str(hcc_code_list)[1:-1].replace(" ", "").replace("'", "").replace('"', '')
    rxhcc_code_list =str(rxhcc_code_list)[1:-1].replace(" ", "").replace("'", "").replace('"', '')

    result_obj = {
        app_constants.HCC_CODE: hcc_code_list,
        app_constants.RXHCC_CODE: rxhcc_code_list
    }

    logger.info(app_constants.GET_HCC_RXHXX_SUCCESSFULL)

    return (
        jsonify(result_obj),
        status.HTTP_200_OK
    )


# STANDARD FUNCTION
def validate_object_id(str_id, collection):
    if not str_id or str_id == "":
        logger.error(microservice_constants.PARAM_UNAVAILABLE[
                         microservice_constants.MESSAGE])
        return make_response(microservice_constants.PARAM_UNAVAILABLE,
                             status.HTTP_404_NOT_FOUND)

    object_id = make_object_id(str_id)
    if not object_id:
        return make_response(
            {
                microservice_constants.MESSAGE:
                    collection + ": " +
                    microservice_constants.INVALID_OBJECT_ID[
                        microservice_constants.MESSAGE]
            },
            status.HTTP_400_BAD_REQUEST
        )

    is_object_exist = \
        check_entity_reference(object_id, collection)

    if not is_object_exist:
        logger.error(
            collection + microservice_constants.DATA_NOT_EXISTS[
                microservice_constants.MESSAGE]
        )
        return make_response(
            {
                microservice_constants.MESSAGE:
                    collection + ": " + microservice_constants.DATA_NOT_EXISTS[
                        microservice_constants.MESSAGE]
            },
            status.HTTP_404_NOT_FOUND
        )

    return microservice_constants.VALID


# STANDARD FUNCTION
def make_object_id(str_id):
    """
    This function converts string to an object id
    :param str_id: str to convert
    :return: object
    """
    try:
        object_id = ObjectId(str_id)
        return object_id
    except Exception as identifier:
        logger.error(str(identifier))
        return None


# STANDARD FUNCTION
def check_entity_reference(object_id, collection_name):
    """
    This function will check whether collection has an entry against
    provided patient object id

    :param collection_name: collection to check
    :param object_id: collection object id
    :return: bool
    """

    is_entry = models.is_entry_exist(
        query={microservice_constants.MONGO_ID: object_id},
        collection_name=collection_name
    )
    return is_entry


# STANDARD FUNCTION
def validate_encounter_icd_object_id(encounter_id, str_id, collection):
    if not str_id or str_id == "":
        logger.error(
            microservice_constants.PARAM_UNAVAILABLE[app_constants.MESSAGE])
        return make_response(microservice_constants.PARAM_UNAVAILABLE,
                             status.HTTP_404_NOT_FOUND)

    object_id = make_object_id(str_id)
    if not object_id:
        return make_response(
            {
                microservice_constants.MESSAGE:
                    collection +
                    ": " +
                    app_constants.ICD +
                    " " +
                    microservice_constants.INVALID_OBJECT_ID[
                        microservice_constants.MESSAGE]
            },
            status.HTTP_400_BAD_REQUEST
        )

    is_object_exist = \
        check_encounter_icd_reference(ObjectId(encounter_id), object_id,
                                      collection)

    if not is_object_exist:
        logger.error(
            collection + ": " + app_constants.ICD +
            microservice_constants.DATA_NOT_EXISTS[
                microservice_constants.MESSAGE]
        )
        return make_response(
            {
                microservice_constants.MESSAGE:
                    collection +
                    ": " +
                    app_constants.ICD +
                    " " +
                    microservice_constants.DATA_NOT_EXISTS[
                        microservice_constants.MESSAGE]
            },
            status.HTTP_404_NOT_FOUND
        )

    return microservice_constants.VALID


# STANDARD FUNCTION
def check_encounter_icd_reference(encounter_id, object_id, collection_name):
    """
    This function will check whether collection has an entry against
    provided patient object id

    :param encounter_id: objectId
    :param collection_name: collection to check
    :param object_id: collection object id
    :return: bool
    """

    is_entry = models.is_entry_exist(
        query={
            microservice_constants.MONGO_ID: encounter_id,
            app_constants.ICDS + "." + microservice_constants.MONGO_ID: object_id
        },
        collection_name=collection_name
    )
    return is_entry
