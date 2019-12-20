import constants as microservice_constants
from manage import microservice_db
from logger import EncounterLogger as logger
import encounter.constants as app_constants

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
        print('-------------------------------------')
        print(encounter_entry)
        return encounter_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def delete_encounter(query, update, upsert):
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
                update_one(query, update, upsert=upsert)
        if encounter_deleted:
            encounter_deleted = app_constants.ENCOUNTER_ID_DELETED
            return encounter_deleted
    
    except Exception as identifier:
        logger.error(str(identifier))
        return None