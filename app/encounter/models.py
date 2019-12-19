import constants as microservice_constants
from manage import microservice_db
from logger import EncounterLogger as logger
import encounter.constants as encounter_const


def is_entry_exist(query, collection_name):
    """
    This will check if collection entry exist against the given object id or not
    :param collection_name: collection to check
    :param query: query to check
    :return: object
    """
    try:
        collection_entry = \
            microservice_db[collection_name].find_one(
                query)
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


def get_attestations(encounter_id):
    """
    This function queries the encounter collection in db to get a particular customer which matches the encounter id
    and returns attestations.
    :param encounter_id: Encounters Object Id
    :return: dict object
    """
    try:
        encounter_response = microservice_db[microservice_constants.ENCOUNTER_COLLECTION] \
            .find_one({microservice_constants.MONGO_ID: encounter_id})

        if encounter_const.ENCOUNTER_ATTESTATION in encounter_response:
            attestations = encounter_response[encounter_const.ENCOUNTER_ATTESTATION]
            return {encounter_const.ENCOUNTER_ATTESTATION: attestations}
        else:
            return {encounter_const.ENCOUNTER_ATTESTATION: {}}

    except Exception as identifier:
        logger.error(str(identifier))
        return None
