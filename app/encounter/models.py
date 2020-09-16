from bson.objectid import ObjectId
import constants as microservice_constants
import encounter.constants as app_constants
from manage import microservice_db
from logger import EncounterLogger as Logger
from pymongo.results import DeleteResult


def get_encounters(patient_msid: ObjectId) -> dict or None:
    """
    Get encounters for a given medical record.

    Query the Encounter collection and get all encounters that belong to a Medical Record.

    Args:
        patient_msid: Patient ObjectId

    Returns:
        dict representation of an encounter
        None if no encounters are found.
    """
    try:
        encounters_list = []

        encounters = microservice_db[microservice_constants.ENCOUNTER_COLLECTION].find(
            {microservice_constants.PATIENT_MSID: patient_msid}
        )

        for encounter in encounters:
            encounter_mapping = {
                microservice_constants.MONGO_ID: app_constants.ENCOUNTER_OBJECT_ID,
                app_constants.DOS: app_constants.DATE_OF_SERVICE,
                app_constants.PATIENT_NAME: app_constants.PATIENT_NAME,
                app_constants.PROVIDER: app_constants.PROVIDER,
                app_constants.PROVIDER_NAME: app_constants.PROVIDER_NAME,
                app_constants.PROVIDER_CRED: app_constants.PROVIDER_CRED,
                app_constants.DOB: app_constants.DATE_OF_BIRTH,
                app_constants.DOS_BOUNDARY_ID: app_constants.DOS_BOUNDARY_ID,
                app_constants.ATTESTATION: app_constants.ATTESTATION,
                app_constants.ATTESTATION_NO: app_constants.ATTESTATION_NO
            }

            encounter_dict = {
                app_constants.ENCOUNTER_OBJECT_ID: "",
                app_constants.DATE_OF_SERVICE: "",
                app_constants.PATIENT_NAME: "",
                app_constants.PROVIDER: "",
                app_constants.PROVIDER_NAME: "",
                app_constants.PROVIDER_CRED: "",
                app_constants.DATE_OF_BIRTH: "",
                app_constants.DOS_BOUNDARY_ID: "",
                app_constants.ATTESTATION: "",
                app_constants.ATTESTATION_NO: ""
            }

            for key in encounter_mapping.keys():
                if key == microservice_constants.MONGO_ID:
                    if key in encounter:
                        encounter_dict[encounter_mapping[key]] = str(encounter[key])

                elif key in encounter:
                    encounter_dict[encounter_mapping[key]] = encounter[key]

            encounters_list.append(encounter_dict)
        return encounters_list

    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def is_entry_exist(query: dict, collection_name: str) -> dict or None:
    """
    Check if query returns a valid document from given collection.

    Args:
        query: collection to check
        collection_name: query to check

    Returns: dict representation of the document or None
    """
    try:
        collection_entry = microservice_db[collection_name].find_one(query)
        return collection_entry
    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def add_encounter(query):
    """
        This adds an entry into encounter collection if no entry is available for
        the given query otherwise update it
        :param query: query to check against
        :return: object
    """
    try:
        encounter_entry = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION
        ].insert_one(query)
        return encounter_entry
    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def add_or_update_encounter(query: dict, update: dict, upsert: bool) -> dict or None:
    """
    This adds or updates an encounter based on the given query.
    Args:
        query: query to check against
        update: what key value pair needs to be updated
        upsert: upsert flag

    Returns: dict representation of an encounter or None
    """
    try:
        encounter_entry = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION
        ].find_one_and_update(query, update, upsert=upsert, return_document=True)
        return encounter_entry
    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def delete_encounter(query: dict) -> DeleteResult or None:
    """
    This delete an entry from encounter collection
    Args:
        query: query to check against

    Returns:
        DeleteResult if delete count is 1
        None if nothing was deleted
    """
    try:
        encounter_deleted = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION
        ].delete_one(query)
        if encounter_deleted.deleted_count == 1:
            encounter_deleted = app_constants.ENCOUNTER_ID_DELETED
            return encounter_deleted
        return None
    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def get_last_dos_boundary_of_patient(query: dict, sort_query: list) -> int:
    """
    Get encounter based on query then sort and return the first encounter.
    Args:
        query: dict to search the encounter collection by
        sort_query: dict to sort

    Returns: last dos boundary id used.
    """
    try:
        encounter_record = (
            microservice_db[microservice_constants.ENCOUNTER_COLLECTION]
            .find(query)
            .sort(sort_query)[0]
        )
        return encounter_record[app_constants.DOS_BOUNDARY_ID]
    except IndexError as e:
        Logger.error(str(e))
        return 0


def get_attestations(encounter_id: ObjectId) -> dict or None:
    """
    Get attestation for a given encounter id.

    queries the database for a given encounter.
    encounter collection in db to get a particular
     customer which matches the encounter id
    and returns attestations.
    Args:
        encounter_id: Encounter Object Id

    Returns:
        dict
        None
    """
    try:
        encounter_response = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION
        ].find_one({microservice_constants.MONGO_ID: encounter_id})

        required_data = {}
        if app_constants.ENCOUNTER_ATTESTATION in encounter_response:
            attestations = encounter_response[app_constants.ENCOUNTER_ATTESTATION]
            required_data[app_constants.ENCOUNTER_ATTESTATION] = attestations
        else:
            required_data[app_constants.ENCOUNTER_ATTESTATION] = {}

        if app_constants.ATTESTATION_NO in encounter_response:
            attestation_no = encounter_response[app_constants.ATTESTATION_NO]
            attestation_no_tag = []
            for _id in attestation_no:
                tag = get_tag_of_attribute_with_value_no_model(
                    {microservice_constants.MONGO_ID: _id}
                )
                if tag is not None:
                    attestation_no_tag.append(tag[app_constants.TAG])
            required_data[app_constants.ATTESTATION_NO] = attestation_no_tag
        else:
            required_data[app_constants.ATTESTATION_NO] = []

        return required_data

    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def update_attestation_model(query, values):
    """
    This function updates the attestation with reference to particular encounterID
    query: query to match,
    values: values to update
    :return: updateResult object
    """

    try:
        update_result = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION
        ].update_one(query, values)

        return update_result
    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def get_id_of_attribute_with_value_no_model(query):
    """
    This function gets the id of the object from attestationTags collections against provided
    attestation attribute
    query: query to match,
    :return: id of the object
    """

    try:
        required_data = microservice_db[
            microservice_constants.ATTESTATION_TAG_COLLECTION
        ].find_one(query, {microservice_constants.MONGO_ID: 1})

        return required_data
    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def find_encounter(query: dict or ObjectId, projection: dict) -> dict or None:
    """
    Search for an encounter based on query,
    Return encounter as defined in the projection dict
    Args:
        query: filter to apply to query
        projection: values to return

    Returns:
        dict representation of an encounter.
        None if no encounter is found
    """
    try:
        encounter_properties = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION
        ].find_one(query, projection)

        return encounter_properties
    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def get_page_number(patient_object_id: ObjectId, page_id: ObjectId) -> None or int or str:
    """
    This function will return page's number for the page_id inside the patient's recordContent
    Args:
        patient_object_id: Medical record id
        page_id: PDF Page id

    Returns:
        int - page number for given page id
        None - no patient entry found
        "page value does not exist in patient entry" - page_id doesnt exist
    """
    try:
        patient_entry = microservice_db[
            microservice_constants.PATIENT_COLLECTION
        ].find_one(
            {
                microservice_constants.MONGO_ID: patient_object_id,
                app_constants.PATIENT_PAGE_ID: page_id
            },
            {
                microservice_constants.MONGO_ID: 0,
                app_constants.PATIENT_PAGE_NUMBER: 1,
                app_constants.PATIENT_PAGE_ID: 1
            }
        )
    except Exception as identifier:
        Logger.error(str(identifier))
        return None

    if patient_entry is None:
        return None
    for child in patient_entry[app_constants.RECORD_CONTENT]:
        if child[app_constants.PAGE_ID] == ObjectId(page_id):
            return int(child[app_constants.PAGE_NUMBER])
    return app_constants.PAGE_VALUE_NOT_FOUND


def get_encounter_object_id(patient_object_id: ObjectId, dos_id: str) -> dict or None:
    """
    This function will return encounter collection object id
    Args:
        patient_object_id: patient's collection object id
        dos_id: dos boundary id

    Returns:
        Dict representation of an encounter
        None if no encounter exist
    """
    try:
        encounter_entry = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION].find_one(
            {
                app_constants.PATIENT_MSID: patient_object_id,
                app_constants.DOS_BOUNDARY_ID: int(dos_id)
            },
            {
                microservice_constants.MONGO_ID: 1
            }
        )
        return encounter_entry
    except Exception as identifier:
        Logger.error(str(identifier))
        return None


def get_tag_of_attribute_with_value_no_model(query):
    """
    This function gets the tag of the object from attestationTags collections against provided id
    query: query to match,
    :return: tag of the object
    """

    try:
        required_data = microservice_db[
            microservice_constants.ATTESTATION_TAG_COLLECTION
        ].find_one(query, {app_constants.TAG: 1, microservice_constants.MONGO_ID: 0})

        return required_data
    except Exception as identifier:
        Logger.error(str(identifier))
        return None
