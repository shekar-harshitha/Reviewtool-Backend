import constants as const
from manage import microservice_db
from logger import GlobalMetadataLogger as logger


def get_customer(key_arg):
    """
    This function queries the customer collection in db to get a particular customer which matches the key_arg
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        user = microservice_db[const.CUSTOMERS_COLLECTION].find_one(key_arg)
        return user
    except AttributeError:
        logger.error("Invalid attribute: " + key_arg)
        return None


def modify_global_metadata(spec, document, upsert, projection):
    """
    This function checks if the document exists in globalmetadata collection with the spec,
    it updates the upload date and patient count; else it inserts a new record
    :param key_arg: specs as filter criteria, document to insert/update, upsert flag
    :return: document object
    """
    try:
        globalmetadata = microservice_db[
            const.GLOBAL_METADATA_COLLECTION
        ].find_one_and_update(
            spec, document, projection=projection, upsert=upsert, return_document=True
        )
        return globalmetadata
    except AttributeError:
        logger.error("Invalid attributes")
        return None
