import json
from datetime import datetime
from bson.objectid import ObjectId
from flask import jsonify, make_response
from flask_api import status
import constants as microservice_constants
import encounter.constants as app_constants
import encounter.models as models
from logger import EncounterLogger as logger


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

    # check if patient_object_id is valid
    patient_collection_id = make_object_id(patient_object_id)
    if not patient_collection_id:
        return make_response(
            app_constants.INVALID_PATIENT_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    # check if patient entry exist
    is_patient_exist = \
        check_entity_reference(patient_collection_id,
                               microservice_constants.PATIENT_COLLECTION)
    if not is_patient_exist:
        logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # check if start_page_id is valid
    page_object_id = make_object_id(start_page_id)
    if not page_object_id:
        return make_response(
            app_constants.INVALID_PAGE_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    # check if page entry exist
    is_page_exist = \
        check_entity_reference(page_object_id,
                               microservice_constants.PAGE_COLLECTION)
    if not is_page_exist:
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


def check_entity_reference(patient_object_id, collection_name):
    """
    This function will check whether patient collection have an entry against
    provided patient object id

    :param collection_name: collection to check
    :param patient_object_id: patient collection object id
    :return: bool
    """

    is_entry = models.is_entry_exist(
        query={microservice_constants.MONGO_ID: patient_object_id},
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

    # check if patient_object_id is valid
    patient_collection_id = make_object_id(patient_object_id)
    if not patient_collection_id:
        return make_response(
            app_constants.INVALID_PATIENT_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    # check if patient entry exist
    is_patient_exist = \
        check_entity_reference(patient_collection_id,
                               microservice_constants.PATIENT_COLLECTION)
    if not is_patient_exist:
        logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # check if encounter_object_id is valid
    encounter_collection_id = make_object_id(encounter_object_id)
    if not encounter_collection_id:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    # check if encounter entry exist
    is_encounter_exist = \
        check_entity_reference(encounter_collection_id,
                               microservice_constants.ENCOUNTER_COLLECTION)
    if not is_encounter_exist:
        logger.error(
            app_constants.ENCOUNTER_DATA_NOT_EXIST[
                microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # check if end_page_id is valid
    page_object_id = make_object_id(end_page_id)
    if not page_object_id:
        return make_response(
            app_constants.INVALID_PAGE_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    # check if page entry exist
    is_page_exist = \
        check_entity_reference(page_object_id,
                               microservice_constants.PAGE_COLLECTION)
    if not is_page_exist:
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
    encounter_dict = {
        app_constants.END_PAGE_ID:
            str(
                encounter_entry[app_constants.POSITIONS_LIST]
                [app_constants.END_PAGE_ID]
            )}
    return jsonify(encounter_dict), status.HTTP_200_OK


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
