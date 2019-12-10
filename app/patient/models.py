from bson.objectid import ObjectId

import constants as const
from manage import microservice_db
from logger import PatientLogger as logger
from patient.constants import SIGNED_URL_KEY


def is_global_metadata(key_arg):
    """
    This function queries the global metadata collection in microservice db
    to check if metadata exist or not

    Arguments:
        key_arg {objectID} -- This is object ID of global metadata collection 
        entry
    Return:
        bool -- true if global metadata entry exist otherwise false
    """
    try:
        global_entry = \
            microservice_db[const.GLOBAL_METADATA_COLLECTION].find_one(key_arg)
        return True
    except Exception as identifier:
        logger.error("Invalid attribute: "+key_arg)
        return False


def is_local_metadata(key_arg):
    """
    This function queries the local metadata collection in microservice db
    to check if metadata exist or not

    Arguments:
        key_arg {objectID} -- This is object ID of global metadata collection 
        entry
    Return:
        bool -- true if local metadata entry exist otherwise false
    """
    try:
        local_entry = \
            microservice_db[const.LOCAL_METADATA_COLLECTION].find_one(key_arg)
        return True
    except Exception as identifier:
        logger.error("Invalid attribute: "+key_arg)
        return False


def add_patient_data(data):
    """
    This function adds a patient entry in patient
    collection.

    Arguments:
        data -- file name of patient,
                year when the file was uploaded,
                s3 path for file
    Return:
        objectID -- patient ID for the added entry
    """
    try:
        patient_data = microservice_db[const.PATIENT_COLLECTION].insert_one(
            data)
        return patient_data.inserted_id
    except Exception as e:
        logger.error("Invalid attributes")
        return None


def update_local_metadata(spec, document, upsert, projection):
    """
    This function updates the patient id in local metadata
    collection.
    
    Arguments:
        spec -- query to filter
        document -- fields to update/insert
        upsert -- upsert flag
        projection -- which fields to display
    
    Returns:
        objectID -- local metadata ID for the updated entry
    """
    try:
        local_metadata = \
            microservice_db[const.LOCAL_METADATA_COLLECTION].\
                find_one_and_update(spec, document,
                                    projection=projection,
                                    upsert=upsert,
                                    return_document=True)
        return local_metadata
    except Exception as e:
        logger.error("Invalid attributes")
        return None


def update_global_metadata(query, document):
    """
    This function adds the patient id in global metadata collection's
    list of patients
    
    Arguments:
        query -- query to filter
        document -- fields to update/insert
    Return:
        bool -- true if everything went well otherwise false
    """
    try:
        global_metadata = \
            microservice_db[const.GLOBAL_METADATA_COLLECTION].update_one(
                query, document)
        return True
    except Exception as identifier:
        logger.error("Invalid attributes")
        return False


def add_patient_record_data(data):
    """
    This function adds a patient record entry in patient record
    collection.

    Arguments:
        data -- patient_object_id
    Return:
        objectID -- patient record ID for the added entry
    """
    try:
        patient_record_data = \
            microservice_db[const.PATIENT_RECORD_COLLECTION].insert_one(data)
        return patient_record_data.inserted_id
    except Exception as e:
        logger.error("Invalid attributes")
        return None


def get_s3_url(patient_id):
    """
    This will check if patient exist against the patient_id or not
    :param patient_id: value for patient's object id
    :return: bool
    """
    try:
        patient_entry = \
            microservice_db[const.PATIENT_COLLECTION].find_one(
                {
                    const.MONGO_ID: ObjectId(patient_id)
                },
                {
                    const.MONGO_ID: 0, SIGNED_URL_KEY: 1
                }
            )
        return patient_entry[SIGNED_URL_KEY]
    except Exception as identifier:
        return False

