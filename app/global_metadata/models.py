from bson.objectid import ObjectId

import constants as const
import global_metadata.constants as global_metadata_const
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
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def modify_global_metadata(spec, document, upsert, projection):
    """
    This function checks if the document exists in globalmetadata collection with the spec,
    it updates the upload date and patient count; else it inserts a new record
    :param key_arg: specs as filter criteria, document to insert/update, upsert flag
    :return: document object
    """
    try:
        globalmetadata = \
            microservice_db[
                const.GLOBAL_METADATA_COLLECTION].find_one_and_update(
                spec, document, projection=projection, upsert=upsert,
                return_document=True
            )
        return globalmetadata
    except Exception as identifier:
        logger.error(str(identifier))
        return None


def get_globalmetadata_id(patient_id):
    """
    This will return the globalmetadata_id
    :param patient_id: value for patient's object id
    :return: object id
    """
    try:
        patient_entry = \
            microservice_db[const.PATIENT_COLLECTION].find_one(
                {
                    const.MONGO_ID: patient_id
                },
                {
                    const.MONGO_ID: 0,
                    global_metadata_const.GLOBAL_METADATA_ATTRIBUTE: 1
                }
            )
        return patient_entry[global_metadata_const.GLOBAL_METADATA_ATTRIBUTE]
    except Exception as identifier:
        logger.error(str(identifier))
        return False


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


def get_customer_name(customer_id):
    """
    This will return the customerName
    :param customer_id: value for customer_id's object id
    :return: Object
    """
    try:
        patient_entry = \
            microservice_db[const.CUSTOMERS_COLLECTION].find_one(
                {
                    const.MONGO_ID: ObjectId(customer_id)
                },
                {
                    const.MONGO_ID: 1, global_metadata_const.CUSTOMER_NAME: 1
                }
            )
        return patient_entry
    except Exception as identifier:
        logger.error(identifier)
        return False
