import constants as microservice_constants
from manage import microservice_db
import nlp.constants as app_constants
from logger import NLPLogger as logger

from bson import ObjectId


#GET PATIENT PDF PAGE
def get_patient_pdf_page(patient_object_id):
    """
    This methods gets the pdf pages value from the patients collection against the given patient id
    :param patient_object_id:
    :return: json, status_code
    """
    try:
        response = microservice_db[
            microservice_constants.PATIENT_COLLECTION].find_one(
                {
                    microservice_constants.MONGO_ID: patient_object_id
                },
                {app_constants.PDF_PAGES: 1, microservice_constants.MONGO_ID: 0}
            )
        if not response:
            return None
            
        return response[app_constants.PDF_PAGES]
        
    except Exception as identifier:
        logger.error(str(identifier))
        return None

# STANDARD FUNCTION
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

def is_patient(key_arg):
    """
    This will check if patient exist against the patient_id or not
    :param key_arg: key value pair for patient's object id
    :return: bool
    """
    try:
        patient_entry = \
            microservice_db[microservice_constants.PATIENT_COLLECTION].find_one(
                key_arg)
        return patient_entry
    except Exception as identifier:
        return False


def add_page_data(data):
    """
    This function adds a page entry in page collection.

    Arguments:
        data -- file name of patient,
                year when the file was uploaded,
                s3 path for file
    Return:
        objectID -- page ID for the added entry
    """
    try:
        page_data = microservice_db[microservice_constants.PAGE_COLLECTION].insert_one(data)
        return page_data.inserted_id
    except Exception as e:
        return None


def get_current_page_id(pipeline):
    """
    This function will get the current page id from patient collection
    :param pipeline: pipeline to execute
    :return: objectID or False
    """
    try:
        current_page_id = microservice_db[microservice_constants.PATIENT_COLLECTION].aggregate(
            pipeline)
        return list(current_page_id)
    except Exception as e:
        return None


def update_page_id(patient_object_id, current_page_id, new_page_id, time_stamp):
    """
    This will update the current page id to new page id in recordContent and
    add a new entry to edit history in patient collection
    :param patient_object_id: the object id of patient object in
            Patient Collection
    :param current_page_id: the current pageId in recordContent in
            Patient Collection
    :param new_page_id: the object id of the new page added into the Page
    collection
    :param time_stamp : timestamp value sent by frontend
    :return: bool
    """

    try:
        update_current_id = microservice_db[microservice_constants.PATIENT_COLLECTION].update(
            {
                app_constants.PATIENT_OBJECT_ID_KEY: patient_object_id,
                app_constants.RECORD_CONTENT_PAGE_ID_KEY: current_page_id
            },
            {app_constants.UPDATE_SET: {app_constants.RECORD_CONTENT_PAGE_ID_FIELD: new_page_id}})
    except Exception as e:
        return False

    try:
        add_to_edit_history = \
            microservice_db[microservice_constants.PATIENT_COLLECTION].update(
                {
                    app_constants.PATIENT_OBJECT_ID_KEY: patient_object_id,
                    app_constants.RECORD_CONTENT_PAGE_ID_KEY: new_page_id},
                {app_constants.UPDATE_ADD_TO_SET: {
                    app_constants.RECORD_CONTENT_EDIT_HISTORY_FIELD: {
                        app_constants.SERVICE_KEY: app_constants.SERVICE_NLP,
                        app_constants.VALUE_KEY: current_page_id,
                        app_constants.TIME_STAMP: time_stamp}}})
    except Exception as e:
        return False
    return True


def get_single_page_number(patient_object_id):
    """

    :param patient_object_id:
    :return:
    """

    try:
        record_content = microservice_db[microservice_constants.PATIENT_COLLECTION].find_one(
            {
                microservice_constants.MONGO_ID: patient_object_id
            },
            {
                microservice_constants.MONGO_ID: 0,
                "recordContent." + app_constants.PAGE_NUMBER: 1
            }
        )
        if record_content:
            if len(record_content["recordContent"]):
                return record_content["recordContent"][0][app_constants.PAGE_NUMBER]
        return None
    except Exception as e:
        return None


def update_page_positions(patient_object_id, current_page_id, new_page_id,
                                logger):
    """
    This function syncs the page positions list in encounter
    :param patient_object_id:
    :param current_page_id:
    :param new_page_id:
    :param logger:
    :return:
    """
    try:
        # sync start page
        filters = {
            microservice_constants.PATIENT_MSID: patient_object_id,
            app_constants.ENCOUNTER_START_PAGE_ID: current_page_id
        }
        query = {
            app_constants.UPDATE_SET: {
                app_constants.ENCOUNTER_START_PAGE_ID: new_page_id
            }
        }
        encounter_entry = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION].update_many(
            filters, query
        )

        # sync end page
        filters = {
            microservice_constants.PATIENT_MSID: patient_object_id,
            app_constants.ENCOUNTER_END_PAGE_ID: current_page_id
        }
        query = {
            app_constants.UPDATE_SET: {
                app_constants.ENCOUNTER_END_PAGE_ID: new_page_id
            }
        }
        encounter_entry = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION].update_many(
            filters, query
        )
        return encounter_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None
