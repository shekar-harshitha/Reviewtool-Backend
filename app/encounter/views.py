import datetime
import json

import constants as microservice_constants
import encounter.constants as app_constants
import encounter.models as models
from bson.objectid import ObjectId
from flask import jsonify, make_response, Response, Request
from flask_api import status
from logger import EncounterLogger as Logger
from save_page.views import add_page, update_page_id, get_current_page_id
from patient.views import get_current_page_text
from nlp.models import update_page_positions


def get_patient_encounters(medical_record_id: str) -> Response:
    """
    Get Encounter of a given MedicalRecord id.

    Args:
        medical_record_id: Medical Record id

    Returns:

    """
    if not medical_record_id or medical_record_id == "":
        Logger.error(app_constants.LOGGER_PATIENT_ID_NOT_FOUND)
        return make_response(
            microservice_constants.PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND
        )

    patient_object_id = make_object_id(medical_record_id)
    if not patient_object_id:
        return make_response(
            app_constants.INVALID_PAGE_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )

    is_patient_exist = check_entity_reference(
        patient_object_id, microservice_constants.PATIENT_COLLECTION
    )
    if not is_patient_exist:
        Logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    encounters = models.get_encounters(patient_object_id)
    if encounters is None:
        return make_response(app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND)
    resp = JSONEncoder().encode(encounters)
    Logger.info(app_constants.LOG_ENCOUNTER_RETRIEVED)
    return make_response(resp, status.HTTP_200_OK)


def get_encounter_attestations(encounter_id: str) -> Response:
    """
    Get an encounters attestation for a given encounter id.

    Args:
        encounter_id: encounter collection document id

    Returns:
        Response
    """
    if not encounter_id or encounter_id == "":
        Logger.error(app_constants.LOGGER_ENCOUNTER_ID_NOT_FOUND)
        return make_response(
            microservice_constants.PARAM_UNAVAILABLE, status.HTTP_404_NOT_FOUND
        )

    encounter_object_id = make_object_id(encounter_id)
    if not encounter_object_id:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )

    is_encounter_exist = check_entity_reference(
        encounter_object_id, microservice_constants.ENCOUNTER_COLLECTION
    )

    if not is_encounter_exist:
        Logger.error(
            app_constants.ENCOUNTER_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    attestations = models.get_attestations(encounter_object_id)
    resp = JSONEncoder().encode(attestations)
    Logger.info(app_constants.LOG_ATTESTATION_RETRIEVED)
    return make_response(resp, status.HTTP_200_OK)


class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)

        if isinstance(o, datetime.datetime):
            if o.utcoffset() is not None:
                o = o - o.utcoffset()
            return o.strftime("%Y-%m-%d %H:%M:%S.%f")
        return json.JSONEncoder.default(self, o)


def edit_encounter_response(request: Request, encounter_id: str) -> Response:
    """
    Update an existing encounter with DOS, DOB, Provider, PatientName and
    upon request from final review tool.
    Args:
        request: DOS, DOB, Provider, PatientName
        encounter_id: encounter id

    Returns: Response
    """
    if not request.data:
        Logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    # check if patient_object_id is valid and entry exists
    encounter_collection_id = check_mongo_entry(
        microservice_constants.ENCOUNTER_COLLECTION, encounter_id
    )
    if encounter_collection_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif encounter_collection_id == app_constants.ENTRY_NOT_EXIST:
        Logger.error(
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
        Logger.error(str(identifier))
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


def initialize_encounter_finalreviewtool(request: Request, medical_record_id: str) -> Response:
    """
    This function will add a new encounter with DOS, DOB, Provider, PatientName and patient
    object id upon request from final review tool.
    Args:
        request: DOS, DOB, Provider, PatientName, startPageId, endPageId(optional)
        medical_record_id: patient_object_id from patient collection

    Returns: Response
    """
    if not request.data:
        Logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    # check if patient_object_id is valid and entry exists
    patient_collection_id = check_mongo_entry(
        microservice_constants.PATIENT_COLLECTION, medical_record_id
    )
    if patient_collection_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif patient_collection_id == app_constants.ENTRY_NOT_EXIST:
        Logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    payload = json.loads(request.data)
    try:
        dos = payload[app_constants.DOS]
        dos_boundary_id = payload[app_constants.DOS_BOUNDARY_ID]
        dob = payload[app_constants.DATE_OF_BIRTH]
        provider = payload[app_constants.PROVIDER]
        provider_cred = payload[app_constants.PROVIDER_CRED]
        provider_name = payload[app_constants.PROVIDER_NAME]
        patient_name = payload[app_constants.PATIENT_NAME]
        start_page_id = payload[app_constants.START_PAGE_ID]
        if app_constants.END_PAGE_ID not in payload:
            end_page_id = payload[app_constants.START_PAGE_ID]
        else:
            end_page_id = payload[app_constants.END_PAGE_ID]
    except Exception as identifier:
        Logger.error(str(identifier))
        return make_response(
            {microservice_constants.MESSAGE: str(identifier)},
            status.HTTP_400_BAD_REQUEST,
        )
    
    # Check if the page Id is in that patient's record Content
    start_page_number = models.get_page_number(
        ObjectId(medical_record_id),
        ObjectId(start_page_id)
    )
    end_page_number = models.get_page_number(
        ObjectId(medical_record_id),
        ObjectId(end_page_id)
    )
    if not start_page_number or not end_page_number:
        Logger.error(app_constants.INVALID_PAGE)
        return app_constants.INVALID_PAGE

    if (start_page_number == app_constants.PAGE_VALUE_NOT_FOUND or
            end_page_number == app_constants.PAGE_VALUE_NOT_FOUND):
        Logger.error(app_constants.PAGE_VALUE_NOT_FOUND)
        return app_constants.PAGE_VALUE_NOT_FOUND

    query = {
        app_constants.DOS: dos,
        app_constants.DOB: dob,
        app_constants.DOS_BOUNDARY_ID: dos_boundary_id,
        app_constants.PROVIDER: provider,
        app_constants.PROVIDER_CRED: provider_cred,
        app_constants.PROVIDER_NAME: provider_name,
        app_constants.PATIENT_NAME: patient_name,
        app_constants.PATIENT_MSID: make_object_id(medical_record_id),
        app_constants.POSITIONS_LIST: {
            app_constants.START_PAGE_ID: make_object_id(start_page_id),
            app_constants.END_PAGE_ID: make_object_id(end_page_id)
        }
    }

    is_inserted = models.add_or_update_encounter(
        query={
            microservice_constants.PATIENT_MSID: make_object_id(medical_record_id),
            microservice_constants.DOS_BOUNDARY_ID: dos_boundary_id
        },
        update={app_constants.SET_FUNCTION: query},
        upsert=True)

    if not is_inserted:
        return make_response(app_constants.FAILED_TO_INSERT_IN_DB, status.HTTP_400_BAD_REQUEST)
    resp = JSONEncoder().encode(query)
    return make_response(resp, status.HTTP_200_OK)


def initialize_encounter(request: Request, medical_record_id: str) -> Response:
    """
    Create an encounter and initialize it with the given encounter Id and MedicalRecord id and
    start_page_id If an encounter already exist update it with the new values.
    Args:
        request: Add_Encounter_Request
        medical_record_id: database id

    Returns: Response
    """
    if not request.data:
        Logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    payload = json.loads(request.data)
    try:
        dos_boundary = int(payload[app_constants.DOS_BOUNDARY_ID])
        start_page_id = payload[app_constants.START_PAGE_ID]
    except Exception as identifier:
        Logger.error(str(identifier))
        return make_response(
            {microservice_constants.MESSAGE: str(identifier)},
            status.HTTP_400_BAD_REQUEST,
        )

    # check if patient_object_id is valid and entry exists
    patient_collection_id = check_mongo_entry(
        microservice_constants.PATIENT_COLLECTION, medical_record_id
    )
    if patient_collection_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_PATIENT_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif patient_collection_id == app_constants.ENTRY_NOT_EXIST:
        Logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # check if encounter already exist then return object id
    encounter_reference = check_encounter_reference(dos_boundary, patient_collection_id)
    if encounter_reference:
        return make_response(
            {app_constants.ENCOUNTER_ID: str(encounter_reference[microservice_constants.MONGO_ID])},
            status.HTTP_200_OK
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
        Logger.error(app_constants.PAGE_ENTRY_NOT_EXIST[microservice_constants.MESSAGE])
        return make_response(
            jsonify(app_constants.PAGE_ENTRY_NOT_EXIST), status.HTTP_400_BAD_REQUEST
        )

    # update/insert encounter collection
    encounter_entry = add_encounter_entry(patient_collection_id, dos_boundary, page_object_id)
    if not encounter_entry:
        Logger.error(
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
    return make_response(encounter_dict, status.HTTP_200_OK)


def check_encounter_reference(
        dos_boundary_id: int,
        patient_collection_id: ObjectId) -> dict or None:
    """
    Check if encounter exist with given boundary id and Medical Record id.

    Args:
        dos_boundary_id: dos boundary id
        patient_collection_id: patient collection object id

    Returns: dict representation of the encounter or None
    """
    is_entry = models.is_entry_exist(
        query={
            microservice_constants.PATIENT_MSID: patient_collection_id,
            app_constants.DOS_BOUNDARY_ID: dos_boundary_id,
        },
        collection_name=microservice_constants.ENCOUNTER_COLLECTION,
    )
    return is_entry


def check_mongo_entry(collection_name: str, object_id: str) -> ObjectId or str:
    """
    Check a collection for a given object_id return ObjectId if valid

    Args:
        collection_name: collection to check against
        object_id: object id of entry

    Returns: ObjectId or String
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


def make_object_id(str_id: str) -> ObjectId or None:
    """
    This function converts string to an ObjectId.
    Will return None if str_id is not a valid ObjectID
    Args:
        str_id: id of 24 hex digits

    Returns: ObjectId or None
    """
    try:
        object_id = ObjectId(str_id)
        return object_id
    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def check_entity_reference(object_id: ObjectId, collection_name: str) -> dict or None:
    """
    Check whether collection has an entry against provided object id

    Args:
        object_id: collection object id
        collection_name: collection to check

    Returns: dict or none
    """
    is_entry = models.is_entry_exist(
        query={microservice_constants.MONGO_ID: object_id},
        collection_name=collection_name,
    )
    return is_entry


def add_encounter_entry(
        patient_collection_id: ObjectId,
        dos_boundary: int,
        start_page_id: ObjectId) -> dict or None:
    """
    Create or update encounter entry
    Args:
        patient_collection_id: patient collection object id
        dos_boundary: dos boundary id
        start_page_id: start page id for dos boundary

    Returns: dict representation of an encounter or None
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


def get_patient_collection_id(medical_record_id: str) -> (ObjectId, Response):
    """
    Given a MedicalRecord id validate its exist in the Database.
    Args:
        medical_record_id: MedicalRecord id

    Returns:
        (ObjectId, Response)
    """
    # check if patient_object_id is valid
    patient_collection_id = make_object_id(medical_record_id)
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
        Logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return (
            patient_collection_id,
            make_response(
                app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
            ),
        )
    return patient_collection_id, None


def get_last_dos_boundary(medical_record_id: str) -> Response:
    """
    Get the largest dosBoundaryId for a given medical record.

    This function expects medical_record_id and then does the following steps.
        1) Check if medical_record_id provided is a valid ObjectId. if it is not,
           response with 400 status code.
        2) If it is valid, then check if the Medical Record exist in db against
           the provided objectId. If does not exists, then return a 404 status code.
        3) If the object exists, then get all the encounters for a given medical record
           and return the dosBoundaryId (If no encounter then 0 will be returned).
    Args:
        medical_record_id: Medical Record id

    Returns:
        Response
    """
    patient_collection_id, response = get_patient_collection_id(medical_record_id)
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


def update_encounter_end_position(request: Request, encounter_id: str) -> Response:
    """
    Update an encounter's end page id field.
    Args:
        request: endPageId
        encounter_id: encounter collection object id

    Returns:
        Response
    """
    if not request.data:
        Logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    payload = json.loads(request.data)
    try:
        end_page_id = payload[app_constants.END_PAGE_ID]
    except Exception as identifier:
        Logger.error(str(identifier))
        return make_response(
            {microservice_constants.MESSAGE: str(identifier)},
            status.HTTP_400_BAD_REQUEST,
        )

    # check if encounter_object_id is valid and encounter entry exist
    encounter_collection_id = check_mongo_entry(
        microservice_constants.ENCOUNTER_COLLECTION, encounter_id
    )
    if encounter_collection_id == app_constants.INVALID_OBJECT_ID:
        return make_response(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID, status.HTTP_400_BAD_REQUEST
        )
    elif encounter_collection_id == app_constants.ENTRY_NOT_EXIST:
        Logger.error(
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
        Logger.error(app_constants.PAGE_ENTRY_NOT_EXIST[microservice_constants.MESSAGE])
        return make_response(
            jsonify(app_constants.PAGE_ENTRY_NOT_EXIST), status.HTTP_400_BAD_REQUEST
        )

    # update/insert encounter collection end page id
    encounter_entry = add_end_page_entry(encounter_collection_id, page_object_id)
    if not encounter_entry:
        Logger.error(
            app_constants.ENCOUNTER_END_PAGE_NOT_ADDED[microservice_constants.MESSAGE]
        )

        return make_response(
            app_constants.ENCOUNTER_END_PAGE_NOT_ADDED, status.HTTP_400_BAD_REQUEST
        )
    return make_response(app_constants.ENCOUNTER_END_PAGE_UPDATED, status.HTTP_200_OK)


def add_end_page_entry(encounter_collection_id: ObjectId, end_page_id: ObjectId) -> dict or None:
    """
    This function will update the end page id of an encounter.
    Args:
        encounter_collection_id: encounter collection object id
        end_page_id: end page id for dos boundary

    Returns:
        dict representation of an encounter or None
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


def deletion_encounter(patient_object_id: str, dos_id: str) -> Response:
    """
    Deletes of encounter by medical record and dos if.
    Args:
        patient_object_id: encounter_id object id
        dos_id: dos boundary id

    Returns:
        Response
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
            Logger.error(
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
            Logger.error(app_constants.ENCOUNTER_ID_NOT_EXIST)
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
                Logger.error(is_deleted)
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
        Logger.error(app_constants.ENCOUNTER_ID_NOT_EXIST)
        return make_response(
            app_constants.ENCOUNTER_ID_NOT_EXIST,
            status.HTTP_404_NOT_FOUND
        )
    except Exception as identifier:
        Logger.error(str(identifier))
        return make_response(
            {app_constants.ERROR: str(identifier)},
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def check_deleted_response(deleted_response) -> None or str:
    """
    Check if the response for deleted object is valid.
    Args:
        deleted_response: response after removing text

    Returns:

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


def delete_encounter_text(properties: dict) -> True or str or Response:
    """
    This will delete dos-boundary tags from text
    Args:
        properties: patientMSID, positions list

    Returns:
        True if ocr text was successfully updated
        str if an error has occurred
        Response if an error has occurred
    """
    if not properties:
        Logger.error(app_constants.PROPERTIES_EMPTY)
        return app_constants.PROPERTIES_EMPTY
    try:
        patient_object_id = properties[app_constants.PATIENT_MSID]
        start_page_id = properties[app_constants.POSITIONS_LIST][
            app_constants.START_PAGE_ID]
        end_page_id = properties[app_constants.POSITIONS_LIST][
            app_constants.END_PAGE_ID]
        dos_id = int(properties[app_constants.DOS_BOUNDARY_ID])
    except Exception as identifier:
        Logger.error(str(identifier))
        return app_constants.INVALID_PARAMETERS[microservice_constants.ERROR]
    # get start_page_number and end_page_number
    start_page_number = models.get_page_number(
        ObjectId(patient_object_id),
        ObjectId(start_page_id)
    )
    end_page_number = models.get_page_number(
        ObjectId(patient_object_id),
        ObjectId(end_page_id)
    )
    if not start_page_number or not end_page_number:
        Logger.error(app_constants.INVALID_PAGE)
        return app_constants.INVALID_PAGE

    if start_page_number == app_constants.PAGE_VALUE_NOT_FOUND or \
            end_page_number == app_constants.PAGE_VALUE_NOT_FOUND:
        Logger.error(app_constants.PAGE_VALUE_NOT_FOUND)
        return app_constants.PAGE_VALUE_NOT_FOUND

    for index in range(start_page_number, end_page_number + 1):
        # get current page id
        current_page_id = get_current_page_id(patient_object_id, index)
        if not current_page_id:
            Logger.error("Invalid attribute: " + str(index))
            return app_constants.PATIENT_ATTRIBUTES_INVALID

        # get the page text by page number
        current_page_entry = get_current_page_text(patient_object_id, index)
        current_page_text = json.loads(current_page_entry[0].get_data())[
            'pageText']
        if current_page_entry[1] == status.HTTP_404_NOT_FOUND:
            Logger.error(app_constants.PAGE_ENTRY_NOT_EXIST)
            return app_constants.PAGE_ENTRY_NOT_EXIST

        # return current_page_text

        # apply transformation
        updated_text = remove_dos_boundary_tags(current_page_text, dos_id)
        if not updated_text:
            Logger.error(app_constants.ERROR_REMOVING_BOUNDARY)
            return app_constants.ERROR_REMOVING_BOUNDARY

        # return updated_text

        # call save edited page
        updated_page_object_id = add_page(datetime.datetime.now(),
                                          patient_object_id, updated_text)
        if not updated_page_object_id:
            Logger.error(app_constants.ERROR_ADDING_PAGE_ENTRY)
            return app_constants.ERROR_ADDING_PAGE_ENTRY

        # return updated_page_object_id
        query_update_page_id = update_page_id(patient_object_id,
                                              current_page_id,
                                              updated_page_object_id,
                                              datetime.datetime.now())
        if not query_update_page_id:
            Logger.error(app_constants.ERROR_UPDATING_PATIENT_PAGE_ID)
            return app_constants.ERROR_UPDATING_PATIENT_PAGE_ID

        # syncing the page positions for remaining encounters
        pages_updated = update_page_positions(
            patient_object_id,
            current_page_id,
            updated_page_object_id,
            Logger
        )
        if not pages_updated:
            Logger.error(app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST)
            return make_response(
                {microservice_constants.MESSAGE: app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST},
                status.HTTP_400_BAD_REQUEST
            )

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
        Logger.error(str(identifier))
        return None


def update_attestation_view(request: Request, encounter_id: str) -> Response:
    """
    Update the attestation for an encounter based on given encounterID.
    Args:
        request: Request body
        encounter_id: encounterId to filter

    Returns:
        Response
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
        Logger.error(
            app_constants.ENCOUNTER_DATA_NOT_EXIST[
                microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    if request.data == b"" or request.data == b"{}":
        Logger.error(microservice_constants.REQUEST_BODY_EMPTY[
                         microservice_constants.MESSAGE])
        return make_response(microservice_constants.REQUEST_BODY_EMPTY,
                             status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    try:
        attestations = payload[app_constants.ENCOUNTER_ATTESTATION]
        user_id = payload[app_constants.USER_ID]
        status_state = payload[app_constants.STATUS]

    except Exception as e:
        Logger.error(str(e) + app_constants.NOT_FOUND)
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
        Logger.error(app_constants.USER_DATA_NOT_EXIST[microservice_constants.MESSAGE])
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
            Logger.error(
                app_constants.STATE_DATA_NOT_EXIST[microservice_constants.MESSAGE]
            )
            return make_response(
                app_constants.STATE_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
            )

    if attestations == "" or user_id == "" or encounter_id == "":
        Logger.error(microservice_constants.INVALID_PARAMETER_VALUES)
        return make_response(
            app_constants.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND
        )

    attestation_no = []

    for attestation in attestations:
        if attestations[attestation] == app_constants.NO:
            _id = models.get_id_of_attribute_with_value_no_model(
                {app_constants.ATTESTATION_ATTRIBUTE: attestation}
            )
            if _id is not None:
                attestation_no.append(_id[microservice_constants.MONGO_ID])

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
        Logger.error(
            app_constants.INVALID_ENCOUNTER_OBJECT_ID[microservice_constants.MESSAGE]
        )
        return make_response(app_constants.ENCOUNTER_INVALID, status.HTTP_404_NOT_FOUND)

    Logger.info(app_constants.ATTESTATION_UPDATED_SUCCESSFULLY)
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
    Args:
        request: dos
        encounter_object_id: encounter collection object id

    Returns:

    """
    if not request.data:
        Logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    payload = json.loads(request.data)
    try:
        dos = payload[app_constants.DOS]
    except Exception as identifier:
        Logger.error(str(identifier))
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
        Logger.error(
            app_constants.ENCOUNTER_DATA_NOT_EXIST[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    # update/insert encounter collection end page id
    encounter_entry = add_dos_value(dos, encounter_collection_id)
    if not encounter_entry:
        Logger.error(
            app_constants.ENCOUNTER_DOS_NOT_ADDED[microservice_constants.MESSAGE]
        )

        return make_response(
            app_constants.ENCOUNTER_DOS_NOT_ADDED, status.HTTP_400_BAD_REQUEST
        )
    return make_response(app_constants.ENCOUNTER_DOS_ADDED, status.HTTP_200_OK)


def add_dos_value(dos: int, encounter_collection_id: ObjectId) -> ():
    """
    update dos value for given encounter id
    Args:
        dos: dos id
        encounter_collection_id: encounter id

    Returns:
        dict representation of an encounter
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


def attestation_verification_view(medical_record_id: str) -> Response:
    """
    This API will verify the attestation for particular patient in encounter collection
    Args:
        medical_record_id: MedicalRecord id

    Returns:
        Response
    """

    valid_medical_record_id = make_object_id(medical_record_id)
    if not valid_medical_record_id:
        return make_response(
            app_constants.INVALID_PATIENT_OBJECT_ID,
            status.HTTP_400_BAD_REQUEST
        )

    is_patient_exist = check_entity_reference(
        valid_medical_record_id,
        microservice_constants.PATIENT_COLLECTION
    )
    if not is_patient_exist:
        Logger.error(
            app_constants.PATIENT_DATA_NOT_EXIST[
                microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.PATIENT_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND
        )

    encounters_list = models.get_encounters(valid_medical_record_id)
    if encounters_list is None:
        return make_response(app_constants.ENCOUNTER_DATA_NOT_EXIST, status.HTTP_404_NOT_FOUND)
    encounters_ids = [
        encounter.get(app_constants.ENCOUNTER_OBJECT_ID) for encounter in encounters_list
    ]
    attestations = []
    for _id in encounters_ids:
        res = get_encounter_attestations(_id)
        attestations.append(json.loads(res[0]))
    rule_list = []
    for attest in attestations:
        if attest.get(app_constants.ATTESTATION):
            rule_list.append(attest.get(app_constants.ATTESTATION))
        else:
            rule_list.append(None)
    if None in rule_list:
        res = {app_constants.IS_ENCOUNTERS_ATTESTED: False}
    else:
        res = {app_constants.IS_ENCOUNTERS_ATTESTED: True}
    return make_response(res, status.HTTP_200_OK)


def get_nlp_data(encounter_id: str) -> Response:
    """
    Get the NLP data for a given encounter.
    Args:
        encounter_id: encounter collection object id

    Returns:
        Response

    """
    encounter_collection_id = check_mongo_entry(
        microservice_constants.ENCOUNTER_COLLECTION, encounter_id)
    if not encounter_collection_id:
        return make_response(app_constants.ENCOUNTER_ID_NOT_FOUND, status.HTTP_400_BAD_REQUEST)
    filters = encounter_collection_id
    projection = {
        app_constants.PATIENT_MSID: 1,
        app_constants.POSITIONS_LIST: 1,
        microservice_constants.MONGO_ID: 0
    }
    encounter_properties = models.find_encounter(filters, projection)
    if not encounter_properties:
        Logger.error(app_constants.ENCOUNTER_ID_NOT_EXIST)
        return make_response(app_constants.ENCOUNTER_ID_NOT_EXIST, status.HTTP_404_NOT_FOUND)
    pages = get_encounter_pages(encounter_properties)
    pages_response = check_for_error_nlp_pages(pages)

    if not pages_response:
        Logger.error(pages_response)
        return make_response({microservice_constants.MESSAGE: pages}, status.HTTP_400_BAD_REQUEST)
    return make_response({app_constants.PAGES: pages}, status.HTTP_200_OK)


def get_encounter_pages(properties: dict) -> list:
    """
    Get ocr pages for given encounters.
    Args:
        properties: dict of encounter properties (PATIENT_MSID, POSITIONS_LIST,
        START_PAGE_ID, END_PAGE_ID)

    Returns:
        list: ocr page data for an encounter
    """
    if not properties:
        Logger.error(app_constants.PROPERTIES_EMPTY)
        return app_constants.EMPTY_PROPERTIES
    try:
        patient_object_id = properties[app_constants.PATIENT_MSID]
        start_page_id = properties[app_constants.POSITIONS_LIST][
            app_constants.START_PAGE_ID]
        end_page_id = properties[app_constants.POSITIONS_LIST][
            app_constants.END_PAGE_ID]
    except Exception as identifier:
        Logger.error(str(identifier))
        return app_constants.INVALID_PARAMETERS[microservice_constants.ERROR]

    # get start_page_number and end_page_number
    start_page_number = models.get_page_number(
        ObjectId(patient_object_id),
        ObjectId(start_page_id)
    )
    end_page_number = models.get_page_number(
        ObjectId(patient_object_id),
        ObjectId(end_page_id)
    )
    if not start_page_number or not end_page_number:
        Logger.error(app_constants.INVALID_PAGE)
        return app_constants.INVALID_PAGE

    if start_page_number == app_constants.PAGE_VALUE_NOT_FOUND or \
            end_page_number == app_constants.PAGE_VALUE_NOT_FOUND:
        Logger.error(app_constants.PAGE_VALUE_NOT_FOUND)
        return app_constants.PAGE_VALUE_NOT_FOUND
    pages = []
    for index in range(start_page_number, end_page_number + 1):
        # get current page id
        current_page_id = get_current_page_id(patient_object_id, index)
        if not current_page_id:
            Logger.error("Invalid attribute: " + str(index))
            return app_constants.PATIENT_ATTRIBUTES_INVALID

        # get the page text by page number
        current_page_entry = get_current_page_text(patient_object_id, index)
        current_page_text = json.loads(current_page_entry[0].get_data())['pageText']
        if current_page_entry[1] == status.HTTP_404_NOT_FOUND:
            Logger.error(app_constants.PAGE_ENTRY_NOT_EXIST)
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
