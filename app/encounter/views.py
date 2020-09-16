import datetime
import json
from typing import Dict

import constants as microservice_constants
import encounter.constants as app_constants
import encounter.models as models
from bson.objectid import ObjectId
from flask import jsonify, make_response, Response
from flask_api import status
from logger import EncounterLogger as logger
from save_page.views import add_page, update_page_id, get_current_page_id
from patient.views import get_current_page_text
from patient.models import get_patient
from nlp.models import update_page_positions



def get_patient_encounters(patient_id):
    """
    This function checks if the document exists in globalmetadata collection
    with the spec,
    it updates the upload date and patient count; else it inserts a new record
    :param: request body
    :return: globalmetadata collection object ID
    """
    if not patient_id or patient_id == "":
        logger.error(app_constants.LOGGER_PATIENT_ID_NOT_FOUND)
        return make_response(
            microservice_constants.PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND
        )

    patient_object_id = make_object_id(patient_id)
    if not patient_object_id:
        return make_response(
            app_constants.INVALID_PAGE_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )

    is_patient_exist = check_entity_reference(
        patient_object_id, microservice_constants.PATIENT_COLLECTION
    )
    if not is_patient_exist:
        logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    encounters = models.get_encounters(patient_object_id)
    if encounters == None:
        return make_response(app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND)
    resp = JSONEncoder().encode(encounters)
    logger.info(app_constants.LOG_ENCOUNTER_RETRIEVED)
    return resp, status.HTTP_200_OK


def get_encounter_attestations(encounter_object_id):
    """
    This function will retrieve attestations from encounter collection.
    :param encounter_object_id: encounter collection document id
    :return: JSON
    """
    if not encounter_object_id or encounter_object_id == "":
        logger.error(app_constants.LOGGER_ENCOUNTER_ID_NOT_FOUND)
        return make_response(
            microservice_constants.PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND
        )

    encounter_object_id = make_object_id(encounter_object_id)
    if not encounter_object_id:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )

    is_encounter_exist = check_entity_reference(
        encounter_object_id, microservice_constants.ENCOUNTER_COLLECTION
    )

    if not is_encounter_exist:
        logger.error(
            app_constants.ENCOUNTER_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    attestations = models.get_attestations(encounter_object_id)

    resp = JSONEncoder().encode(attestations)
    logger.info(app_constants.LOG_ATTESTATION_RETRIEVED)
    return resp, status.HTTP_200_OK


class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)

        if isinstance(o, datetime.datetime):
            if o.utcoffset() is not None:
                o = o - o.utcoffset()
            return o.strftime("%Y-%m-%d %H:%M:%S.%f")
        return json.JSONEncoder.default(self, o)


def edit_encounter_response(request, encounter_object_id):
    """
    This function will update an existing encounter with DOS, DOB, Provider, PatientName and
    upon request from finalreviewtool.
    :param request: DOS, DOB, Provider, PatientName
    :param encounter_object_id: encounter_object_id from encounter collection
    :return: JSON
    """
    if not request.data:
        logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    # check if patient_object_id is valid and entry exists
    encounter_collection_id = check_mongo_entry(
        microservice_constants.ENCOUNTER_COLLECTION, encounter_object_id
    )
    if encounter_collection_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif encounter_collection_id == app_constants.ENTRY_NOT_EXIST:
        logger.error(
            app_constants.ENCOUNTER_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    payload = json.loads(request.data)
    try:
        dos = payload[app_constants.DOS]
        dob = payload[app_constants.DOB]
        provider = payload[app_constants.PROVIDER]
        patient_name = payload[app_constants.PATIENT_NAME]
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {microservice_constants.MESSAGE: str(identifier)},
            status.HTTP_400_BAD_REQUEST,
        )

    query = {microservice_constants.MONGO_ID: encounter_collection_id}
    update = {
        app_constants.SET_FUNCTION: {
            app_constants.DOS: dos,
            app_constants.DOB: dob,
            app_constants.PROVIDER: provider,
            app_constants.PATIENT_NAME: patient_name,
        }
    }
    encounter_entry = models.add_or_update_encounter(
        query=query, update=update, upsert=False
    )
    resp = JSONEncoder().encode(encounter_entry)
    return make_response(resp, status.HTTP_200_OK)


def initialize_encounter_finalreviewtool(request, patient_object_id):
    """
    This function will add a new encounter with DOS, DOB, Provider, PatientName and patient
    object id upon request from finalreviewtool.
    :param request: DOS, DOB, Provider, PatientName, startPageId, endPageId(optional)
    :param patient_object_id: patient_object_id from patient collection
    :return: JSON
    """
    if not request.data:
        logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    # check if patient_object_id is valid and entry exists
    patient_collection_id = check_mongo_entry(
        microservice_constants.PATIENT_COLLECTION, patient_object_id
    )
    if patient_collection_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif patient_collection_id == app_constants.ENTRY_NOT_EXIST:
        logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )
    

    payload = json.loads(request.data)
    try:
        dos = payload[app_constants.DOS]
        dosBoundaryId = payload[app_constants.DOS_BOUNDARY_ID]
        dob = payload[app_constants.DATE_OF_BIRTH]
        provider = payload[app_constants.PROVIDER]
        providerCred = payload[app_constants.PROVIDER_CRED]
        providerName = payload[app_constants.PROVIDER_NAME]
        patient_name = payload[app_constants.PATIENT_NAME]
        startPageId = payload[app_constants.START_PAGE_ID]
        if app_constants.END_PAGE_ID not in payload:
            endPageId = payload[app_constants.START_PAGE_ID]
        else:
            endPageId = payload[app_constants.END_PAGE_ID]
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {microservice_constants.MESSAGE: str(identifier)},
            status.HTTP_400_BAD_REQUEST,
        )
    
    # Check if the page Id is in that patient's record Content
    start_page_number = models.get_page_number(ObjectId(patient_object_id),
                                               ObjectId(startPageId))
    end_page_number = models.get_page_number(ObjectId(patient_object_id),
                                               ObjectId(endPageId))
    if not start_page_number or not end_page_number:
        logger.error(app_constants.INVALID_PAGE)
        return app_constants.INVALID_PAGE

    if start_page_number == app_constants.PAGE_VALUE_NOT_FOUND or \
            end_page_number == app_constants.PAGE_VALUE_NOT_FOUND:
        logger.error(app_constants.PAGE_VALUE_NOT_FOUND)
        return app_constants.PAGE_VALUE_NOT_FOUND

    query = {
        app_constants.DOS: dos,
        app_constants.DOB: dob,
        app_constants.DOS_BOUNDARY_ID: dosBoundaryId,
        app_constants.PROVIDER: provider,
        app_constants.PROVIDER_CRED: providerCred,
        app_constants.PROVIDER_NAME: providerName,
        app_constants.PATIENT_NAME: patient_name,
        app_constants.PATIENT_MSID: make_object_id(patient_object_id),
        app_constants.POSITIONS_LIST: {app_constants.START_PAGE_ID: make_object_id(startPageId),
        app_constants.END_PAGE_ID: make_object_id(endPageId)}
    }

    is_inserted = models.add_or_update_encounter(query={"patientMSID": make_object_id(patient_object_id),
                                                        "dosBoundaryId": dosBoundaryId},
                                                 update={app_constants.SET_FUNCTION: query}, upsert=True)

    if not is_inserted:
        return make_response(
            app_constants.FAILED_TO_INSERT_IN_DB, status.HTTP_400_BAD_REQUEST
        )
    resp = JSONEncoder().encode(query)
    return make_response(resp, status.HTTP_200_OK)


def initialize_encounter(request, patient_object_id):
    """
    This function will initialize the encounter with DOS number, patient
    object id and start_page.
    :param request: DOS_number, start_page_id
    :param patient_object_id: patient_object_id from patient collection
    :return: JSON
    """
    if not request.data:
        logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    payload = json.loads(request.data)
    try:
        dos_boundary = int(payload[app_constants.DOS_BOUNDARY_ID])
        start_page_id = payload[app_constants.START_PAGE_ID]
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {microservice_constants.MESSAGE: str(identifier)},
            status.HTTP_400_BAD_REQUEST,
        )

    # check if patient_object_id is valid and entry exists
    patient_collection_id = check_mongo_entry(
        microservice_constants.PATIENT_COLLECTION, patient_object_id
    )
    if patient_collection_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_PATIENT_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif patient_collection_id == app_constants.ENTRY_NOT_EXIST:
        logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # check if encounter already exist then return object id
    encounter_reference = check_encounter_reference(dos_boundary, patient_collection_id)
    if encounter_reference:
        return (
            jsonify(
                {
                    app_constants.ENCOUNTER_ID: str(
                        encounter_reference[microservice_constants.MONGO_ID]
                    )
                }
            ),
            status.HTTP_200_OK,
        )

    # check if start_page_id is valid and entry exist in page collection
    page_object_id = check_mongo_entry(
        microservice_constants.PAGE_COLLECTION, start_page_id
    )
    if page_object_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_PAGE_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif page_object_id == app_constants.ENTRY_NOT_EXIST:
        logger.error(app_constants.PAGE_ENTRY_NOT_EXIST[microservice_constants.MESSAGE])
        return make_response(
            jsonify(app_constants.PAGE_ENTRY_NOT_EXIST), status.HTTP_400_BAD_REQUEST
        )

    # update/insert encounter collection
    encounter_entry = add_encounter_entry(
        patient_collection_id, dos_boundary, page_object_id
    )
    if not encounter_entry:
        logger.error(
            app_constants.ENCOUNTER_ENTRY_NOT_CREATED[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_ENTRY_NOT_CREATED, status.HTTP_400_BAD_REQUEST
        )
    encounter_dict = {
        app_constants.ENCOUNTER_ID: str(
            encounter_entry[microservice_constants.MONGO_ID]
        )
    }
    return jsonify(encounter_dict), status.HTTP_200_OK


def check_encounter_reference(dos_boundary_id, patient_collection_id):
    """
    This function will check if we already have the encounter_entry then just
    return the encounter_object_id
    :param dos_boundary_id: dos boundary id
    :param patient_collection_id: patient collection object id
    :return:
    """
    is_entry = models.is_entry_exist(
        query={
            microservice_constants.PATIENT_MSID: patient_collection_id,
            app_constants.DOS_BOUNDARY_ID: dos_boundary_id,
        },
        collection_name=microservice_constants.ENCOUNTER_COLLECTION,
    )
    return is_entry


def check_mongo_entry(collection_name, object_id):
    """
    This API will make mongo id and then check for collection entry
    :param collection_name: collection to check against
    :param object_id: object id of entry
    :return: str or collection_id
    """
    # check if object_id is valid
    collection_id = make_object_id(object_id)
    if not collection_id:
        return app_constants.INVALID_OBJECT_ID

    # check if patient entry exist
    is_entry_exist = check_entity_reference(collection_id, collection_name)
    if not is_entry_exist:
        return app_constants.ENTRY_NOT_EXIST
    return collection_id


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
        collection_name=collection_name,
    )
    return is_entry


def add_encounter_entry(patient_collection_id, dos_boundary, start_page_id):
    """
    This function will upsert encounter collection entry
    :param patient_collection_id: patient collection object id
    :param dos_boundary: dos boundary id
    :param start_page_id: start page id for dos boundary
    :return:
    """
    query = {
        microservice_constants.PATIENT_MSID: patient_collection_id,
        app_constants.DOS_BOUNDARY_ID: dos_boundary,
    }
    update = {
        app_constants.SET_FUNCTION: {
            app_constants.POSITIONS_LIST: {app_constants.START_PAGE_ID: start_page_id}
        }
    }
    upsert = True
    encounter_entry = models.add_or_update_encounter(
        query=query, update=update, upsert=upsert
    )
    return encounter_entry


def get_patient_collection_id(patient_object_id: str):
    # check if patient_object_id is valid
    patient_collection_id = make_object_id(patient_object_id)
    if not patient_collection_id:
        return (
            patient_collection_id,
            make_response(
                app_constants.INVALID_PATIENT_OBJECT_ID, status.HTTP_400_BAD_REQUEST
            ),
        )

    # check if patient entry exist
    is_patient_exist = check_entity_reference(
        patient_collection_id, microservice_constants.PATIENT_COLLECTION
    )
    if not is_patient_exist:
        logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return (
            patient_collection_id,
            make_response(
                app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
            ),
        )
    return patient_collection_id, None


def get_last_dos_boundary(patient_object_id: str) -> (Response, Dict[str, str]):
    """
    :param patient_object_id:

    This function gets the patient_object_id and then does the following steps.
        1) Check if patient_object_id provided is a valid ObjectId. if it is not,
           response with 400 status code will be sent
        2) If it is valid, then check if the patient record exist in db against
           the provided objectId. if not exists, then return 404 status code.
        3) If object exists, then get all the encounters against that patient and
           return the dosBoundaryId (If no encounter then 0 will be returned).
    :return Response:
    """
    patient_collection_id, response = get_patient_collection_id(patient_object_id)
    if isinstance(response, Response):
        return response
    query = {microservice_constants.PATIENT_MSID: patient_collection_id}
    sort_query = [
        (app_constants.DOS_BOUNDARY_ID, microservice_constants.DESCENDING_ORDER)
    ]
    max_dos_boundary_id = models.get_last_dos_boundary_of_patient(query, sort_query)
    response = app_constants.GET_MAX_DOS_BOUNDARY_RESPONSE
    response[app_constants.BOUNDARY_NUMBER] = max_dos_boundary_id
    return make_response(response, status.HTTP_200_OK)


def update_encounter_end_position(request, encounter_object_id):
    """
    This function will upsert the endPageId in the positions list of
    encounter collection
    :param request: endPageId
    :param encounter_object_id: encounter collection object id
    :return: JSON
    """
    if not request.data:
        logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    payload = json.loads(request.data)
    try:
        end_page_id = payload[app_constants.END_PAGE_ID]
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {microservice_constants.MESSAGE: str(identifier)},
            status.HTTP_400_BAD_REQUEST,
        )

    # check if encounter_object_id is valid and encounter entry exist
    encounter_collection_id = check_mongo_entry(
        microservice_constants.ENCOUNTER_COLLECTION, encounter_object_id
    )
    if encounter_collection_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif encounter_collection_id == app_constants.ENTRY_NOT_EXIST:
        logger.error(
            app_constants.ENCOUNTER_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # check if end_page_id is valid and entry exist in page collection
    page_object_id = check_mongo_entry(
        microservice_constants.PAGE_COLLECTION, end_page_id
    )
    if page_object_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_PAGE_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif page_object_id == app_constants.ENTRY_NOT_EXIST:
        logger.error(app_constants.PAGE_ENTRY_NOT_EXIST[microservice_constants.MESSAGE])
        return make_response(
            jsonify(app_constants.PAGE_ENTRY_NOT_EXIST), status.HTTP_400_BAD_REQUEST
        )

    # update/insert encounter collection end page id
    encounter_entry = add_end_page_entry(encounter_collection_id, page_object_id)
    if not encounter_entry:
        logger.error(
            app_constants.ENCOUNTER_END_PAGE_NOT_ADDED[microservice_constants.MESSAGE]
        )

        return make_response(
            app_constants.ENCOUNTER_END_PAGE_NOT_ADDED, status.HTTP_400_BAD_REQUEST
        )
    return jsonify(app_constants.ENCOUNTER_END_PAGE_UPDATED), status.HTTP_200_OK


def add_end_page_entry(encounter_collection_id, end_page_id):
    """
    This function will upsert end page id to encounter collection
    :param encounter_collection_id: encounter collection object id
    :param end_page_id: end page id for dos boundary
    :return:
    """
    query = {microservice_constants.MONGO_ID: encounter_collection_id}
    update = {
        app_constants.SET_FUNCTION: {app_constants.POSITION_END_PAGE: end_page_id}
    }
    upsert = False
    encounter_entry = models.add_or_update_encounter(
        query=query, update=update, upsert=upsert
    )
    return encounter_entry


def deletion_encounter(patient_object_id, dos_id):
    """
    This function will delete encounter_id from encounter collection
    :param dos_id: dos boundary id
    :param patient_object_id: encounter_id object id
    :return: json
    """
    try:
        # check if patient_object_id is valid and entry exists
        patient_collection_id = check_mongo_entry(
            microservice_constants.PATIENT_COLLECTION, patient_object_id
        )
        if patient_collection_id == app_constants.INVALID_OBJECT_ID:
            return make_response(
                app_constants.INVALID_PATIENT_OBJECT_ID,
                status.HTTP_400_BAD_REQUEST
            )
        elif patient_collection_id == app_constants.ENTRY_NOT_EXIST:
            logger.error(
                app_constants.PATIENT_DATA_NOT_EXIST[
                    microservice_constants.MESSAGE]
            )
            return make_response(
                app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
            )

        encounter_id = models.get_encounter_object_id(patient_collection_id,
                                                      dos_id)
        if not encounter_id:
            return make_response(
                app_constants.ENCOUNTER_ID_NOT_FOUND,
                status.HTTP_400_BAD_REQUEST
            )
        filters = encounter_id
        projection = {
            app_constants.PATIENT_MSID: 1,
            app_constants.POSITIONS_LIST: 1,
            app_constants.DOS_BOUNDARY_ID: 1,
            microservice_constants.MONGO_ID: 0
        }
        encounter_properties = models.find_encounter(filters, projection)

        if not encounter_properties:
            logger.error(app_constants.ENCOUNTER_ID_NOT_EXIST)
            return make_response(
                app_constants.ENCOUNTER_ID_NOT_EXIST,
                status.HTTP_404_NOT_FOUND
            )
        encounter_deleted = models.delete_encounter(
            query=filters
        )
        if encounter_deleted:
            # delete from text if the encounter is deleted
            is_deleted = delete_encounter_text(
                encounter_properties)

            deleted_response = check_deleted_response(is_deleted)
            if not deleted_response:
                logger.error(is_deleted)
                return make_response(
                    jsonify(
                        {
                            microservice_constants.MESSAGE:
                                is_deleted
                        }
                    ), status.HTTP_400_BAD_REQUEST)
            return make_response(
                jsonify({microservice_constants.MESSAGE: is_deleted}),
                status.HTTP_200_OK
            )
        logger.error(app_constants.ENCOUNTER_ID_NOT_EXIST)
        return make_response(
            app_constants.ENCOUNTER_ID_NOT_EXIST,
            status.HTTP_404_NOT_FOUND
        )
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def check_deleted_response(deleted_response):
    """
    This function will check the response for deleted object
    :param deleted_response: response after removing text
    :return:
    """
    deleted_invalid_responses = [app_constants.PROPERTIES_EMPTY,
                                 app_constants.INVALID_PARAMETERS,
                                 app_constants.INVALID_PAGE,
                                 app_constants.PAGE_VALUE_NOT_FOUND,
                                 app_constants.PATIENT_ATTRIBUTES_INVALID,
                                 app_constants.PAGE_ENTRY_NOT_EXIST,
                                 app_constants.ERROR_REMOVING_BOUNDARY,
                                 app_constants.ERROR_REMOVING_BOUNDARY,
                                 app_constants.ERROR_ADDING_PAGE_ENTRY,
                                 app_constants.ERROR_UPDATING_PATIENT_PAGE_ID]
    if deleted_response in deleted_invalid_responses:
        return None
    return deleted_response


def delete_encounter_text(properties):
    """
    This will delete dosboundary tags from text
    :param properties: patientMSID, positions list
    :return: bool
    """
    if not properties:
        logger.error(app_constants.PROPERTIES_EMPTY)
        return app_constants.PROPERTIES_EMPTY
    try:
        patient_object_id = properties[app_constants.PATIENT_MSID]
        start_page_id = properties[app_constants.POSITIONS_LIST][
            app_constants.START_PAGE_ID]
        end_page_id = properties[app_constants.POSITIONS_LIST][
            app_constants.END_PAGE_ID]
        dos_id = int(properties[app_constants.DOS_BOUNDARY_ID])
    except Exception as identifier:
        logger.error(str(identifier))
        return app_constants.INVALID_PARAMETERS[microservice_constants.ERROR]
    # get start_page_number and end_page_number
    start_page_number = models.get_page_number(ObjectId(patient_object_id),
                                               ObjectId(start_page_id))
    end_page_number = models.get_page_number(ObjectId(patient_object_id),
                                               ObjectId(end_page_id))
    if not start_page_number or not end_page_number:
        logger.error(app_constants.INVALID_PAGE)
        return app_constants.INVALID_PAGE

    if start_page_number == app_constants.PAGE_VALUE_NOT_FOUND or \
            end_page_number == app_constants.PAGE_VALUE_NOT_FOUND:
        logger.error(app_constants.PAGE_VALUE_NOT_FOUND)
        return app_constants.PAGE_VALUE_NOT_FOUND

    for index in range(start_page_number, end_page_number + 1):
        # get current page id
        current_page_id = get_current_page_id(patient_object_id, index)
        if not current_page_id:
            logger.error("Invalid attribute: " + str(index))
            return app_constants.PATIENT_ATTRIBUTES_INVALID

        # get the page text by page number
        current_page_entry = get_current_page_text(patient_object_id, index)
        current_page_text = json.loads(current_page_entry[0].get_data())[
            'pageText']
        if current_page_entry[1] == status.HTTP_404_NOT_FOUND:
            logger.error(app_constants.PAGE_ENTRY_NOT_EXIST)
            return app_constants.PAGE_ENTRY_NOT_EXIST

        # return current_page_text

        # apply transformation
        updated_text = remove_dos_boundary_tags(current_page_text, dos_id)
        if not updated_text:
            logger.error(app_constants.ERROR_REMOVING_BOUNDARY)
            return app_constants.ERROR_REMOVING_BOUNDARY

        # return updated_text

        # call save edited page
        updated_page_object_id = add_page(datetime.datetime.now(),
                                          patient_object_id, updated_text)
        if not updated_page_object_id:
            logger.error(app_constants.ERROR_ADDING_PAGE_ENTRY)
            return app_constants.ERROR_ADDING_PAGE_ENTRY

        # return updated_page_object_id
        query_update_page_id = update_page_id(patient_object_id,
                                              current_page_id,
                                              updated_page_object_id,
                                              datetime.datetime.now())
        if not query_update_page_id:
            logger.error(app_constants.ERROR_UPDATING_PATIENT_PAGE_ID)
            return app_constants.ERROR_UPDATING_PATIENT_PAGE_ID

        #syncing the page positions for remaining encounters
        pages_updated = update_page_positions(patient_object_id,
                                          current_page_id,
                                          updated_page_object_id, logger)
        if not pages_updated:
            logger.error(app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST)
            return make_response(
                {
                    MESSAGE: app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST
                },
                status.HTTP_400_BAD_REQUEST)

        # increment indexer
        index += 1
    return True


def remove_dos_boundary_tags(page_text, index):
    """
    This function will remove dos boundary tags from text
    :param page_text:
    :param index:
    :return:
    """
    try:
        opening_tag = app_constants.DOS_BOUNDARY_OPENING_TAG_START + str(
            index) + \
                      app_constants.DOS_BOUNDARY_OPENING_TAG_END
        closing_tag = app_constants.DOS_BOUNDARY_CLOSING_TAG
        splitted_text = page_text.split(opening_tag)

        splitted_text[1] = splitted_text[1].replace(closing_tag,
                                                    app_constants.EMPTY_STRING,
                                                    1)

        result = app_constants.EMPTY_STRING
        for element in splitted_text:
            result += element
        return result
    except Exception as identifier:
        logger.error(str(identifier))
        return None


# UPDATE ATTESTATION
def update_attestation_view(request, encounter_id):
    """
    This function updates attestation in the document in encounter
    collection based on given encounterID.
    :param: request body, encounterId to filter
    :return: success or failure message
    """

    encounter_object_id = make_object_id(encounter_id)
    if not encounter_object_id:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    is_encounter_exist = \
        check_entity_reference(encounter_object_id,
                               microservice_constants.ENCOUNTER_COLLECTION)
    if not is_encounter_exist:
        logger.error(
            app_constants.ENCOUNTER_DATA_NOT_EXIST[
                microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    if request.data == b"" or request.data == b"{}":
        logger.error(microservice_constants.REQUEST_BODY_EMPTY[
                         microservice_constants.MESSAGE])
        return make_response(microservice_constants.REQUEST_BODY_EMPTY,
                             status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    try:
        attestations = payload[app_constants.ENCOUNTER_ATTESTATION]
        user_id = payload[app_constants.USER_ID]
        status_state = payload[app_constants.STATUS]

    except Exception as e:
        logger.error(str(e) + app_constants.NOT_FOUND)
        return make_response(
            {app_constants.ERROR: str(e) + app_constants.NOT_FOUND},
            status.HTTP_404_NOT_FOUND
        )

    user_object_id = make_object_id(user_id)
    if not user_object_id:
        return make_response(
            app_constants.INVALID_USER_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    is_user_existing = check_entity_reference(
        user_object_id, microservice_constants.USERS_COLLECTION
    )
    if not is_user_existing:
        logger.error(app_constants.USER_DATA_NOT_EXIST[microservice_constants.MESSAGE])
        return make_response(
            app_constants.USER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    if status_state == "":
        status_object_id = ""
    else:
        status_object_id = make_object_id(status_state)
        if not status_object_id:
            return make_response(
                app_constants.INVALID_STATE_OBJECT_ID, status.HTTP_400_BAD_REQUEST
            )

        is_state_existing = check_entity_reference(
            status_object_id, microservice_constants.STAGES_COLLECTION
        )
        if not is_state_existing:
            logger.error(
                app_constants.STATE_DATA_NOT_EXIST[microservice_constants.MESSAGE]
            )
            return make_response(
                app_constants.STATE_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
            )

    if attestations == "" or user_id == "" or encounter_id == "":
        logger.error(microservice_constants.INVALID_PARAMETER_VALUES)
        return make_response(
            app_constants.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND
        )

    attestation_no = []

    for attestation in attestations:
        if attestations[attestation] == app_constants.NO:
            id = models.get_id_of_attribute_with_value_no_model({app_constants.ATTESTATION_ATTRIBUTE: attestation})
            if id is not None:
                attestation_no.append(id[microservice_constants.MONGO_ID])

    attestations[app_constants.USER_ID] = ObjectId(user_id)
    attestations[app_constants.TIME_STAMP_MONGO_KEY] = datetime.datetime.today()

    updated_attestation = models.update_attestation_model(
        {microservice_constants.MONGO_ID: ObjectId(encounter_id)},
        {
            "$set": {
                app_constants.ATTESTATION: attestations,
                app_constants.STATUS: status_object_id,
                app_constants.ATTESTATION_NO: attestation_no
            }
        },
    )

    if updated_attestation.raw_result["n"] == 0:
        logger.error(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID[microservice_constants.MESSAGE]
        )
        return make_response(app_constants.ENCOUNTER_INVALID, status.HTTP_404_NOT_FOUND)

    logger.info(app_constants.ATTESTATION_UPDATED_SUCCESSFULLY)
    return make_response(
        {
            microservice_constants.MESSAGE: app_constants.ATTESTATION_UPDATED_SUCCESSFULLY
        },
        status.HTTP_200_OK
    )


def add_dos_encounters(request, encounter_object_id):
    """
    This function will verify encounter_object_id and then add a key value
    pair to encounter collection
    :param request: key_value for dos
    :param encounter_object_id: encounter collection object id
    :return: JSON and status code
    """
    if not request.data:
        logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    payload = json.loads(request.data)
    try:
        dos = payload[app_constants.DOS]
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {microservice_constants.MESSAGE: str(identifier)},
            status.HTTP_400_BAD_REQUEST,
        )

    # check if encounter_object_id is valid and encounter entry exist
    encounter_collection_id = check_mongo_entry(
        microservice_constants.ENCOUNTER_COLLECTION, encounter_object_id
    )
    if encounter_collection_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif encounter_collection_id == app_constants.ENTRY_NOT_EXIST:
        logger.error(
            app_constants.ENCOUNTER_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # update/insert encounter collection end page id
    encounter_entry = add_dos_value(dos, encounter_collection_id)
    if not encounter_entry:
        logger.error(
            app_constants.ENCOUNTER_DOS_NOT_ADDED[microservice_constants.MESSAGE]
        )

        return make_response(
            app_constants.ENCOUNTER_DOS_NOT_ADDED, status.HTTP_400_BAD_REQUEST
        )
    return jsonify(app_constants.ENCOUNTER_DOS_ADDED), status.HTTP_200_OK


def add_dos_value(dos, encounter_collection_id):
    """
    This function will upsert dos value to encounter document
    :param dos: dos value
    :param encounter_collection_id: encounter collection object id
    :return:
    """
    query = {microservice_constants.MONGO_ID: encounter_collection_id}
    update = {app_constants.SET_FUNCTION: {app_constants.DOS: dos}}
    upsert = False
    encounter_entry = models.add_or_update_encounter(
        query=query, update=update, upsert=upsert
    )
    return encounter_entry


def add_tags_per_page(encounter_collection_id: ObjectId, page_number: int,
                      tags: dict) -> dict:
    """
    Adds tags per page in the encounter collection.

    :param encounter_collection_id: Encounter Document Id
    :type encounter_collection_id: ObjectId
    :param page_number: Number of the page being processed
    :type page_number: int
    :param tags: Parsed tags
    :type tags: dict
    :return: Return document
    :rtype: dict
    """
    query = {
        microservice_constants.MONGO_ID: encounter_collection_id
    }

    update = {
        app_constants.SET_FUNCTION: {
            app_constants.TAGS_PER_PAGE_DOT + str(page_number): tags
        }
    }
    upsert = False

    encounter_entry = models.add_or_update_encounter(
        query=query, update=update, upsert=upsert
    )

    return encounter_entry


def add_patient_name(encounter_collection_id: ObjectId,
                     patient_name: str) -> dict:
    """
    Adds Patient Name in given encounters collection's document.

    :param encounter_collection_id: Encounters Document Id
    :type encounter_collection_id: ObjectId
    :param patient_name: Name of the Patient extracted by XML parser
    :type patient_name: str
    :return: Updated Encounters Document.
    :rtype: dict
    """
    query = {
        microservice_constants.MONGO_ID: encounter_collection_id
    }
    update = {
        app_constants.SET_FUNCTION: {
            app_constants.PATIENT_NAME: patient_name
        }
    }
    upsert = False

    encounter_entry = models.add_or_update_encounter(
        query=query, update=update, upsert=upsert
    )

    return encounter_entry


def add_dob(encounter_collection_id: ObjectId, dob: str) -> dict:
    """
    Adds dob in given encounters collection's document.

    :param encounter_collection_id: Encounters Object Id
    :type encounter_collection_id: ObjectId
    :param dob: Date of Birth
    :type dob: str
    :return: Updated Encounters Document
    :rtype: dict
    """
    query = {
        microservice_constants.MONGO_ID: encounter_collection_id
    }
    update = {
        app_constants.SET_FUNCTION: {
            app_constants.DOB: dob
        }
    }
    upsert = False

    encounter_entry = models.add_or_update_encounter(
        query=query, update=update, upsert=upsert
    )

    return encounter_entry


def add_provider(encounter_collection_id: ObjectId, provider: str) -> dict:
    """
    Adds provider in given encounters collection's document.

    :param encounter_collection_id: Encounters Object Id
    :type encounter_collection_id: ObjectId
    :param provider: Provider name
    :type provider: str
    :return: Updated Encounters Document
    :rtype: dict
    """
    query = {
        microservice_constants.MONGO_ID: encounter_collection_id
    }
    update = {
        app_constants.SET_FUNCTION: {
            app_constants.PROVIDER_CRED: provider
        }
    }
    upsert = False

    encounter_entry = models.add_or_update_encounter(
        query=query, update=update, upsert=upsert
    )

    return encounter_entry


#VERIFY ENCOUNTERS ATTESTATION FOR PATIENT
def attestation_verification_view(patient_object_id):
    """
    This API will verify the attestation for particular patient in encounter collection
    :param: patient_object_id
    :return: true or false message
    """

    is_valid_patient_object_id = make_object_id(patient_object_id)
    if not is_valid_patient_object_id:
        return make_response(
            app_constants.INVALID_PATIENT_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    is_patient_exist = \
        check_entity_reference(ObjectId(patient_object_id),
                               microservice_constants.PATIENT_COLLECTION)
    if not is_patient_exist:
        logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[
                microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    encounters_list = models.get_encounters(ObjectId(patient_object_id))
    if encounters_list == None:
        return make_response(app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND)
    encounters_ids = [data.get(app_constants.ENCOUNTER_OBJECT_ID) for data in encounters_list]
    attestations = []
    for id in encounters_ids:
        res = get_encounter_attestations(id)
        attestations.append(json.loads(res[0]))
    rule_list = []
    for attest in attestations:
        if attest.get(app_constants.ATTESTATION):
            rule_list.append(attest.get(app_constants.ATTESTATION))
        else:
            rule_list.append(None)
    if None in rule_list:
        res =  { app_constants.IS_ENCOUNTERS_ATTESTED: False }
    else:
        res = { app_constants.IS_ENCOUNTERS_ATTESTED: True }
    return jsonify(res), status.HTTP_200_OK
    
def get_nlp_data(encounter_object_id):
    """
    This function will return pages for a specific encounter
    :param encounter_object_id: encounter collection object id
    :return: JSON
    """
    encounter_collection_id = check_mongo_entry(
        microservice_constants.ENCOUNTER_COLLECTION, encounter_object_id)
    if not encounter_collection_id:
        return make_response(
            app_constants.ENCOUNTER_ID_NOT_FOUND,
            status.HTTP_400_BAD_REQUEST
        )
    filters = encounter_collection_id
    projection = {
        app_constants.PATIENT_MSID: 1,
        app_constants.POSITIONS_LIST: 1,
        microservice_constants.MONGO_ID: 0
    }
    encounter_properties = models.find_encounter(filters, projection)
    if not encounter_properties:
        logger.error(app_constants.ENCOUNTER_ID_NOT_EXIST)
        return make_response(
            app_constants.ENCOUNTER_ID_NOT_EXIST,
            status.HTTP_404_NOT_FOUND
        )
    pages = get_encounter_pages(encounter_properties)
    pages_response = check_for_error_nlp_pages(pages)

    if not pages_response:
        logger.error(pages_response)
        return make_response(
            jsonify(
                {
                    microservice_constants.MESSAGE:
                        pages
                }
            ), status.HTTP_400_BAD_REQUEST)
    return make_response(
        jsonify({app_constants.PAGES: pages}),
        status.HTTP_200_OK
    )


def get_encounter_pages(properties):
    """
    This will return pages or error messages
    :param properties:
    :return:
    """
    if not properties:
        logger.error(app_constants.PROPERTIES_EMPTY)
        return app_constants.EMPTY_PROPERTIES
    try:
        patient_object_id = properties[app_constants.PATIENT_MSID]
        start_page_id = properties[app_constants.POSITIONS_LIST][
            app_constants.START_PAGE_ID]
        end_page_id = properties[app_constants.POSITIONS_LIST][
            app_constants.END_PAGE_ID]
    except Exception as identifier:
        logger.error(str(identifier))
        return app_constants.INVALID_PARAMETERS[microservice_constants.ERROR]

    # get start_page_number and end_page_number
    start_page_number = models.get_page_number(ObjectId(patient_object_id),
                                               ObjectId(start_page_id))
    end_page_number = models.get_page_number(ObjectId(patient_object_id),
                                               ObjectId(end_page_id))
    if not start_page_number or not end_page_number:
        logger.error(app_constants.INVALID_PAGE)
        return app_constants.INVALID_PAGE

    if start_page_number == app_constants.PAGE_VALUE_NOT_FOUND or \
            end_page_number == app_constants.PAGE_VALUE_NOT_FOUND:
        logger.error(app_constants.PAGE_VALUE_NOT_FOUND)
        return app_constants.PAGE_VALUE_NOT_FOUND
    pages = []
    for index in range(start_page_number, end_page_number + 1):
        # get current page id
        current_page_id = get_current_page_id(patient_object_id, index)
        if not current_page_id:
            logger.error("Invalid attribute: " + str(index))
            return app_constants.PATIENT_ATTRIBUTES_INVALID

        # get the page text by page number
        current_page_entry = get_current_page_text(patient_object_id, index)
        current_page_text = json.loads(current_page_entry[0].get_data())[
            'pageText']
        if current_page_entry[1] == status.HTTP_404_NOT_FOUND:
            logger.error(app_constants.PAGE_ENTRY_NOT_EXIST)
            return app_constants.PAGE_ENTRY_NOT_EXIST
        page_properties = {
            app_constants.PAGE_ID: str(current_page_id),
            app_constants.PAGE_NUMBER: int(index),
            app_constants.PAGE_TEXT: current_page_text
        }
        pages.append(page_properties)
        # increment indexer
        index += 1
    return pages


def check_for_error_nlp_pages(response):

    """
    This function will check the response for nlp pages output
    :param response: response after removing text
    :return:
    """
    invalid_responses = [app_constants.EMPTY_PROPERTIES,
                         app_constants.INVALID_PARAMETERS[
                             microservice_constants.ERROR],
                         app_constants.INVALID_PAGE,
                         app_constants.PAGE_VALUE_NOT_FOUND,
                         app_constants.PATIENT_ATTRIBUTES_INVALID,
                         app_constants.PAGE_ENTRY_NOT_EXIST]
    if response in invalid_responses:
        return None
    return response
