import constants as const
from manage import microservice_db
from save_page.constants import *

def is_patient(key_arg):
    """
    This will check if patient exist against the patient_id or not
    :param key_arg: key value pair for patient's object id
    :return: bool
    """
    try:
        patient_entry = \
            microservice_db[PATIENT_COLLECTION].find_one(
                key_arg)
        return True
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
        page_data = microservice_db[PAGE_COLLECTION].insert_one(data)
        return page_data.inserted_id
    except Exception as e:
        return None


def get_current_page_id(pipeline):
    """
    This function will get the current page id from patient collection
    :param pipeline: pipeline to execute
    :return: objectID or False
    """
    # print(patient_object_id)
    # print(page_number)
    try:
        current_page_id = microservice_db[PATIENT_COLLECTION].aggregate(
            pipeline)
        return list(current_page_id)
    except Exception as e:
        return None

