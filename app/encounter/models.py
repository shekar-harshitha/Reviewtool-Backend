from bson.objectid import ObjectId
import constants as microservice_constants
import encounter.constants as app_constants
from global_metadata.models import get_customer_id, get_customer_name
from manage import microservice_db
from logger import EncounterLogger as logger


def get_encounters(patient_msid):
    """
    This function queries the customer collection in db to get a particular
    customer which matches the key_arg
    :param patient_msid: Patient Object Id
    :return: dict object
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
                app_constants.PROVIDER_CRED: app_constants.PROVIDER,
                app_constants.DOB: app_constants.DATE_OF_BIRTH,
                app_constants.DOS_BOUNDARY_ID: app_constants.DOS_BOUNDARY_ID
            }

            encounter_dict = {
                app_constants.ENCOUNTER_OBJECT_ID: "",
                app_constants.DATE_OF_SERVICE: "",
                app_constants.PATIENT_NAME: "",
                app_constants.PROVIDER: "",
                app_constants.DATE_OF_BIRTH: "",
                app_constants.DOS_BOUNDARY_ID: ""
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
        logger.error(str(identifier))
        raise identifier
        return None

def get_encounters_attestation(patient_msid):
    """
    This function queries the customer collection in db to get a particular
    customer which matches the key_arg
    :param patient_msid: Patient Object Id
    :return: dict object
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
                app_constants.PROVIDER_CRED: app_constants.PROVIDER,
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
        logger.error(str(identifier))
        raise identifier
        return None

def is_entry_exist(query, collection_name):
    """
    This will check if collection entry exist against the given object id or not
    :param collection_name: collection to check
    :param query: query to check
    :return: object
    """
    try:
        collection_entry = microservice_db[collection_name].find_one(query)
        return collection_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def add_encounter(query):
    """
        This adds an entry into encounter collection if no entry is available for
        the given query otherwise update it
        :param query: query to check against
        :param update: what key value pair needs to be updated
        :param upsert: upsert flag
        :return: object
    """
    try:
        encounter_entry = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION
        ].insert_one(query)
        return encounter_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def add_or_update_encounter(query, update, upsert):
    """
    This adds an entry into encounter collection if no entry is available for
    the given query otherwise update it
    :param query: query to check against
    :param update: what key value pair needs to be updated
    :param upsert: upsert flag
    :return: object
    """
    try:
        encounter_entry = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION
        ].find_one_and_update(query, update, upsert=upsert, return_document=True)
        return encounter_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def delete_encounter(query):
    """
    This delete an entry from encounter collection 
    :param query: query to check against
    :return: json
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
        logger.error(str(identifier))
        return None


def get_last_dos_boundary_of_patient(query: str, sort_query: str) -> int:
    """
    This function gets the max_dos_boundary number against a patient's object
     id provided.
    :param query:
    :param sort_query:
    :return max_dos_boundary number:
    """
    try:
        encounter_record = (
            microservice_db[microservice_constants.ENCOUNTER_COLLECTION]
            .find(query)
            .sort(sort_query)[0]
        )
        return encounter_record[app_constants.DOS_BOUNDARY_ID]
    except IndexError as e:
        logger.error(str(e))
        return 0


def get_attestations(encounter_id):
    """
    This function queries the encounter collection in db to get a particular
     customer which matches the encounter id
    and returns attestations.
    :param encounter_id: Encounters Object Id
    :return: dict object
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
            for id in attestation_no:
                tag = get_tag_of_attribute_with_value_no_model({microservice_constants.MONGO_ID: id})
                if tag is not None:
                    attestation_no_tag.append(tag[app_constants.TAG])
            required_data[app_constants.ATTESTATION_NO] = attestation_no_tag
        else:
            required_data[app_constants.ATTESTATION_NO] = []

        return required_data

    except Exception as identifier:
        logger.error(str(identifier))
        return None


# UPDTAE ATTESTATION
def update_attestation_model(query, values):
    """
    This function updates the attestaion with reference to particular encounterID
    :param key_arg: query to match, values to update
    :return: updateResult object
    """

    try:
        updateResult = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION
        ].update_one(query, values)

        return updateResult
    except Exception as identifier:
        logger.error(str(identifier))
        return None


#GET IDS AGAINST PROVIDED ATTESTATION ATTRIBUTE
def get_id_of_attribute_with_value_no_model(query):
    """
    This function gets the id of the object from attestationTags collections against provided attestation attribute
    :param key_arg: query to match
    :return: id of the object
    """

    try:
        required_data = microservice_db[
            microservice_constants.ATTESTATION_TAG_COLLECTION
        ].find_one(query, {microservice_constants.MONGO_ID: 1})

        return required_data
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def find_encounter(query, projection):
    """
    Find an encounter against encounter collection id
    :param projection: values to return
    :param query: filter to apply to query
    :return: patientMSID, startPageId, endPageId
    """
    try:
        encounter_properties = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION].\
            find_one(query, projection)

        return encounter_properties
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def get_page_number(patient_object_id, page_id):
    """
    This function will return page number for a given patient object id and
    page id
    :param patient_object_id: patient collection's object id
    :param page_id: page collection object id
    :return: int or None
    """
    try:
        patient_entry = microservice_db[
            microservice_constants.PATIENT_COLLECTION].find_one(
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
        return patient_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def get_encounter_object_id(patient_object_id, dos_id):
    """
    This function will return encounter collection object id
    :param patient_object_id: patient's collection object id
    :param dos_id: dos boundary id
    :return: object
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
        logger.error(str(identifier))
        return None


#GET TAG AGAINST PROVIDED ID
def get_tag_of_attribute_with_value_no_model(query):
    """
    This function gets the tag of the object from attestationTags collections against provided id
    :param key_arg: query to match
    :return: tag of the object
    """

    try:
        required_data = microservice_db[
            microservice_constants.ATTESTATION_TAG_COLLECTION
        ].find_one(query, {app_constants.TAG: 1, microservice_constants.MONGO_ID: 0})

        return required_data
    except Exception as identifier:
        logger.error(str(identifier))
        return None
