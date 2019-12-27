from bson.objectid import ObjectId
import constants as microservice_constants
import encounter.constants as app_constants
import icd.constants as icd_constants
from global_metadata.models import get_customer_id, get_customer_name
from manage import microservice_db
from logger import EncounterLogger as logger


def get_provider_information(patient_object_id):
    """
    This will return the customer_id
    :param patient_object_id: value for patient's object id
    :return: object id
    """
    try:
        patient_object_id = ObjectId(patient_object_id)

        patients_response = microservice_db[microservice_constants.PATIENT_COLLECTION] \
            .find_one({microservice_constants.MONGO_ID: patient_object_id})
        customer_id = get_customer_id(
            patients_response[app_constants.GLOBAL_METADATA_ID])
        if customer_id:
            customers_response = get_customer_name(customer_id)

        customer_mapping = {
            app_constants.CUSTOMER_NAME: app_constants.PROVIDER
        }

        patient_dict = {}

        if customer_id:
            for key in customer_mapping.keys():
                if key in customers_response:
                    patient_dict[customer_mapping[key]
                                 ] = customers_response[key]

        return patient_dict

    except Exception as attribute:
        logger.error(str(attribute))
        return None


def get_encounters(patient_msid):
    """
    This function queries the customer collection in db to get a particular
    customer which matches the key_arg
    :param patient_msid: Patient Object Id
    :return: dict object
    """
    try:
        encounters_list = []

        encounters = microservice_db[microservice_constants.ENCOUNTER_COLLECTION] \
            .find({microservice_constants.PATIENT_MSID: patient_msid})

        for encounter in encounters:
            encounter_mapping = {
                app_constants.PATIENT_NAME: app_constants.PATIENT_NAME,
                app_constants.DOB: app_constants.DATE_OF_BIRTH,
                microservice_constants.MONGO_ID: app_constants.ENCOUNTER_OBJECT_ID,
                app_constants.DOS: app_constants.DATE_OF_SERVICE,
                app_constants.DOS_BOUNDARY_ID: app_constants.DOS_BOUNDARY_ID,
                app_constants.PATIENT_MSID: app_constants.PATIENT_MSID,
                app_constants.PROVIDER_CRED: app_constants.PROVIDER,
                app_constants.POSITIONS_LIST: app_constants.POSITIONS_LIST,
                icd_constants.ICDS: icd_constants.ICDS,
                app_constants.ATTESTATIONS: app_constants.ATTESTATIONS,
                microservice_constants.STATUS: microservice_constants.STATUS
            }

            encounter_dict = {
                app_constants.PATIENT_NAME: '',
                app_constants.DATE_OF_BIRTH: '',
                app_constants.ENCOUNTER_OBJECT_ID: '',
                app_constants.DATE_OF_SERVICE: '',
                app_constants.DOS_BOUNDARY_ID: '',
                app_constants.PATIENT_MSID: '',
                app_constants.PROVIDER: '',
                app_constants.POSITIONS_LIST: {},
                icd_constants.ICDS: [],
                app_constants.ATTESTATIONS: {},
                microservice_constants.STATUS: ''
            }

            for key in encounter_mapping.keys():
                if key == microservice_constants.MONGO_ID:
                    if key in encounter:
                        encounter_dict[encounter_mapping[key]] = str(
                            encounter[key]
                        )

                elif key == microservice_constants.PATIENT_MSID:
                    if key in encounter:
                        encounter_dict[encounter_mapping[key]] = str(
                            encounter[key]
                        )

                elif key == microservice_constants.STATUS:
                    if key in encounter:
                        encounter_dict[encounter_mapping[key]] = str(
                            encounter[key]
                        )

                        encounter_dict[encounter_mapping[key]] = str(
                            encounter[key])

                elif key == icd_constants.ICDS:
                    if key in encounter:
                        for _icd in encounter[key]:
                            if microservice_constants.MONGO_ID in _icd:
                                _icd[microservice_constants.MONGO_ID] = str(
                                    _icd[microservice_constants.MONGO_ID]
                                )

                            if microservice_constants.STATUS in _icd:
                                _icd[microservice_constants.STATUS] = str(
                                    _icd[microservice_constants.STATUS]
                                )

                            encounter_dict[encounter_mapping[key]
                                           ] = encounter[key]

                elif key == app_constants.POSITIONS_LIST:
                    if key in encounter:
                        if app_constants.START_PAGE_ID in encounter[key]:
                            encounter[key][app_constants.START_PAGE_ID] = str(
                                encounter[key][app_constants.START_PAGE_ID]
                            )

                        if app_constants.END_PAGE_ID in encounter[key]:
                            encounter[key][app_constants.END_PAGE_ID] = str(
                                encounter[key][app_constants.END_PAGE_ID]
                            )

                        encounter_dict[encounter_mapping[key]] = encounter[key]

                elif key == app_constants.ATTESTATIONS:
                    if key in encounter:
                        if app_constants.USER_ID in encounter[key]:
                            encounter[key][app_constants.USER_ID] = str(
                                encounter[key][app_constants.USER_ID])

                        encounter_dict[encounter_mapping[key]] = encounter[key]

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


def add_encounter(query, update, upsert):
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
            microservice_constants.ENCOUNTER_COLLECTION]. \
            find_one_and_update(query, update, upsert=upsert,
                                return_document=True)
        return encounter_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def delete_encounter(query):
    """
    This delete an entry from encounter collection 
    :param query: query to check against
    :param update: what key value pair needs to be updated
    :param upsert: upsert flag
    :return: json
    """
    try:
        encounter_deleted = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION].\
            delete_one(query)
        if encounter_deleted.deleted_count == 1:
            encounter_deleted = app_constants.ENCOUNTER_ID_DELETED
            return encounter_deleted
        return None
    except Exception as identifier:
        logger.error(str(identifier))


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
        encounter_response = microservice_db[microservice_constants.ENCOUNTER_COLLECTION] \
            .find_one({microservice_constants.MONGO_ID: encounter_id})

        if app_constants.ENCOUNTER_ATTESTATION in encounter_response:
            attestations = encounter_response[app_constants
                                              .ENCOUNTER_ATTESTATION]
            return {app_constants.ENCOUNTER_ATTESTATION: attestations}
        else:
            return {app_constants.ENCOUNTER_ATTESTATION: {}}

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
        updateResult = microservice_db[microservice_constants
                                       .ENCOUNTER_COLLECTION].update_one(query,
                                                                         values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating attestation against encounter"
        )
        return None
