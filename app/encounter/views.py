import json
from flask import jsonify, make_response
from flask_api import status
from bson.objectid import ObjectId
import encounter.constants as app_constants
from logger import EncounterLogger as logger
import constants as microservice_constants
import encounter.models as models
import datetime


def get_patient_encounters(patient_id):
    """
    This function checks if the document exists in globalmetadata collection with the spec,
    it updates the upload date and patient count; else it inserts a new record
    :param: request body
    :return: globalmetadata collection object ID
    """
    if not patient_id or patient_id == "":
        logger.error(app_constants.LOGGER_PATIENT_ID_NOT_FOUND)
        return make_response(microservice_constants.PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND)

    patient_object_id = make_object_id(patient_id)
    if not patient_object_id:
        return make_response(
            app_constants.INVALID_PAGE_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    is_patient_exist = \
        check_entity_reference(patient_object_id,
                               microservice_constants.PATIENT_COLLECTION)
    if not is_patient_exist:
        logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    patient = models.get_patient_information(patient_object_id)

    encounters = models.get_encounters(patient_object_id, patient)

    resp = encounters
    logger.info(app_constants.LOG_ENCOUNTER_RETRIEVED)
    return jsonify(resp), status.HTTP_200_OK


def get_encounter_attestations(encounter_object_id):
    """
    This function will retrieve attestations from encounter collection.
    :param encounter_object_id: encounter collection document id
    :return: JSON
    """
    if not encounter_object_id or encounter_object_id == "":
        logger.error(app_constants.LOGGER_ENCOUNTER_ID_NOT_FOUND)
        return make_response(microservice_constants.PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND)

    encounter_object_id = make_object_id(encounter_object_id)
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
            app_constants.ENCOUNTER_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    attestations = models.get_attestations(encounter_object_id)

    resp = attestations
    logger.info(app_constants.LOG_ATTESTATION_RETRIEVED)
    return jsonify(resp), status.HTTP_200_OK


def initialize_encounter(request, patient_object_id):
    """
    This function will initialize the encounter with DOS number, patient
    object id and start_page.
    :param request: DOS_number, start_page_id
    :param patient_object_id: patient_object_id from patient collection
    :return: JSON
    """
    if not request.data:
        logger.error(app_constants.REQUEST_BODY_EMPTY[
                         microservice_constants.MESSAGE])
        return make_response(app_constants.REQUEST_BODY_EMPTY,
                             status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)
    try:
        dos_boundary = int(payload[app_constants.DOS_BOUNDARY_ID])
        start_page_id = payload[app_constants.START_PAGE_ID]
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: str(identifier)
            },
            status.HTTP_400_BAD_REQUEST
        )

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
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # check if start_page_id is valid and entry exist in page collection
    page_object_id = check_mongo_entry(microservice_constants.PAGE_COLLECTION,
                                       start_page_id)
    if page_object_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_PAGE_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )
    elif page_object_id == app_constants.ENTRY_NOT_EXIST:
        logger.error(
            app_constants.PAGE_ENTRY_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            jsonify(app_constants.PAGE_ENTRY_NOT_EXIST),
            status.HTTP_400_BAD_REQUEST
        )

    # update/insert encounter collection
    encounter_entry = add_encounter_entry(
        patient_collection_id, dos_boundary, page_object_id
    )
    if not encounter_entry:
        logger.error(
            app_constants.ENCOUNTER_ENTRY_NOT_CREATED[
                microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_ENTRY_NOT_CREATED,
            status.HTTP_400_BAD_REQUEST
        )
    encounter_dict = {
        app_constants.ENCOUNTER_ID:
            str(encounter_entry[microservice_constants.MONGO_ID])}
    return jsonify(encounter_dict), status.HTTP_200_OK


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
    is_entry_exist = \
        check_entity_reference(collection_id, collection_name)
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
        collection_name=collection_name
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
        app_constants.DOS_BOUNDARY_ID: dos_boundary
    }
    update = {
        app_constants.SET_FUNCTION: {
            app_constants.POSITIONS_LIST: {
                app_constants.START_PAGE_ID: start_page_id
            }
        }
    }
    upsert = True
    encounter_entry = models.add_encounter(
        query=query, update=update, upsert=upsert
    )
    return encounter_entry


def update_encounter_end_position(request, patient_object_id,
                                  encounter_object_id):
    """
    This function will upsert the endPageId in the positions list of
    encounter collection
    :param request: endPageId
    :param patient_object_id: patient collection object id
    :param encounter_object_id: encounter collection object id
    :return: JSON
    """
    if not request.data:
        logger.error(app_constants.REQUEST_BODY_EMPTY[
                         microservice_constants.MESSAGE])
        return make_response(app_constants.REQUEST_BODY_EMPTY,
                             status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)
    try:
        end_page_id = payload[app_constants.END_PAGE_ID]
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: str(identifier)
            },
            status.HTTP_400_BAD_REQUEST
        )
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
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # check if encounter_object_id is valid and encounter entry exist
    encounter_collection_id = check_mongo_entry(
        microservice_constants.ENCOUNTER_COLLECTION, encounter_object_id
    )
    if encounter_collection_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )
    elif encounter_collection_id == app_constants.ENTRY_NOT_EXIST:
        logger.error(
            app_constants.ENCOUNTER_DATA_NOT_EXIST[
                microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # check if end_page_id is valid and entry exist in page collection
    page_object_id = check_mongo_entry(microservice_constants.PAGE_COLLECTION,
                                       end_page_id)
    if page_object_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_PAGE_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )
    elif page_object_id == app_constants.ENTRY_NOT_EXIST:
        logger.error(
            app_constants.PAGE_ENTRY_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            jsonify(app_constants.PAGE_ENTRY_NOT_EXIST),
            status.HTTP_400_BAD_REQUEST
        )

    # update/insert encounter collection end page id
    encounter_entry = add_end_page_entry(
        patient_collection_id, encounter_collection_id, page_object_id
    )
    if not encounter_entry:
        logger.error(
            app_constants.ENCOUNTER_END_PAGE_NOT_ADDED[
                microservice_constants.MESSAGE]
        )

        return make_response(
            app_constants.ENCOUNTER_END_PAGE_NOT_ADDED,
            status.HTTP_400_BAD_REQUEST
        )
    return jsonify(app_constants.ENCOUNTER_END_PAGE_UPDATED), status.HTTP_200_OK


def add_end_page_entry(patient_collection_id, encounter_collection_id,
                       end_page_id):
    """
    This function will upsert end page id to encounter collection
    :param patient_collection_id: patient collection's object id
    :param encounter_collection_id: encounter collection object id
    :param end_page_id: end page id for dos boundary
    :return:
    """
    query = {
        microservice_constants.PATIENT_MSID: patient_collection_id,
        microservice_constants.MONGO_ID: encounter_collection_id
    }
    update = {
        app_constants.SET_FUNCTION: {
            app_constants.POSITION_END_PAGE: end_page_id
        }
    }
    upsert = False
    encounter_entry = models.add_encounter(
        query=query, update=update, upsert=upsert
    )
    return encounter_entry


# UPDTAE ATTESTATION
def update_attestation_view(request, encounter_id):
    """
    This function updtaes comment in the document in workflow-management-view collection based on given patientID.
    :param: request body, patientId to filter
    :return: success or failure message
    """

    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(microservice_constants.REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    try:
        attestations = payload[app_constants.ATTESTATIONS]
        user_id = payload[app_constants.USER_ID]

    except Exception as e:
        logger.error(str(e) + app_constants.NOT_FOUND)
        return make_response(
            {app_constants.ERROR: str(e) + app_constants.NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    if attestations == "" or user_id == "" or encounter_id == "":
        logger.error("Invalid parameter values.")
        return make_response(app_constants.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND)

    attestations[app_constants.USER_ID] = ObjectId(user_id)
    attestations[app_constants.TIME_STAMP_MONGO_KEY] = datetime.datetime.today()

    updated_attestation = models.update_attestation_model(
        {microservice_constants.MONGO_ID: ObjectId(encounter_id)},
        {"$set": {app_constants.ATTESTATION: attestations}}
    )

    if updated_attestation.raw_result['n'] == 0:
        logger.error("Invalid Encounter ID provided.")
        return make_response(app_constants.ENCOUNTER_INVALID, status.HTTP_404_NOT_FOUND)

    return (
        jsonify({"message": "attestation updated successfully"}),
        status.HTTP_200_OK,
    )
    logger.info('attestation updated successfully')