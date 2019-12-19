import constants as microservice_constants
import encounter.constants as app_constants
from manage import microservice_db
from logger import EncounterLogger as logger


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
            microservice_constants.ENCOUNTER_COLLECTION
        ].find_one_and_update(query, update, upsert=upsert, return_document=True)
        return encounter_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def get_last_dos_boundary_of_patient(query: str, sort_query: str) -> int:
    """
    This function gets the max_dos_boundary number against a patient's object id provided.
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
