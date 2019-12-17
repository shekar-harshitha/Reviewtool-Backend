from bson.objectid import ObjectId

import constants as const
import global_metadata.constants as global_metadata_const
from manage import microservice_db
from logger import GlobalMetadataLogger as logger


def get_encounters(key_arg):
    """
    This function queries the customer collection in db to get a particular customer which matches the key_arg
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        user = microservice_db[const.ENCOUNTER_COLLECTION].find(key_arg)
        return user
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def get_customer_id(globalmetadata_id):
    """
    This will return the customer_id
    :param globalmetadata_id: value for globalmetadata_id's object id
    :return: object id
    """
    try:
        globalmetadata_entry = \
            microservice_db[const.GLOBAL_METADATA_COLLECTION].find_one(
                {
                    const.MONGO_ID: ObjectId(globalmetadata_id)
                },
                {
                    const.MONGO_ID: 0, global_metadata_const.CUST_ID: 1
                }
            )
        return globalmetadata_entry[global_metadata_const.CUST_ID]
    except Exception as attribute:
        logger.error(str(attribute))
        return False