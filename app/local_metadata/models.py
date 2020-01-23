import constants as const
from manage import microservice_db
from logger import LocalMetadataLogger as logger


def get_global_metadata(key_arg):
    """
    This function queries the globalmetadata collection in db to get a particular globalmetadata which matches the key_arg
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        globalmetadata = microservice_db[const.GLOBAL_METADATA_COLLECTION].find_one(key_arg)
        return globalmetadata
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None


def add_local_metadata(document):
    """
    This function adds the document in local metadata collection
    :param key_arg: document to insert
    :return: document object
    """
    try:
        localmetadata = microservice_db[const.LOCAL_METADATA_COLLECTION].insert_one(document)
        return localmetadata
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None

    
def update_global_metadata(document, update):
    """
    This function updates the global metadata collection with reference to the local metadata id
    :param key_arg: document to match, update data
    :return: document object
    """
    try:
        globalmetadata = microservice_db[const.GLOBAL_METADATA_COLLECTION].update_one(document, update)
        return globalmetadata
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None


def get_local_metadata(key_arg):
    """
    This function queries the globalmetadata collection in db to get a particular globalmetadata which matches the key_arg
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        globalmetadata = microservice_db[const.LOCAL_METADATA_COLLECTION].find_one(key_arg)
        return globalmetadata
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None


def update_local_metadata(document, update):
    """
    This function updates the global metadata collection with reference to the local metadata id
    :param key_arg: document to match, update data
    :return: document object
    """
    try:
        localmetadata = microservice_db[const.LOCAL_METADATA_COLLECTION].update_one(document, update)
        return localmetadata
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None