import constants as const
from manage import microservice_db
from ocr.constants import PATIENT_COLLECTION, PAGE_COLLECTION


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


def add_ocr_patient_data(spec, document, upsert, projection):
    """
    This function will add the json to patient's collection for the given
    patient object id

    :param spec: query to filter
    :param document: fields to update/insert
    :param upsert: upsert flag
    :param projection: which fields to display
    :return: bool
    """
    try:
        patient_id = \
            microservice_db[PATIENT_COLLECTION]. \
                find_one_and_update(spec, document,
                                    projection=projection,
                                    upsert=upsert,
                                    return_document=True)
        return True
    except Exception as e:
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


def update_patient(query, document):
    """
    This function adds the patient's page data in patient collection with
    page id given by page collection

    Arguments:
        query -- query to filter
        document -- fields to update/insert
    Return:
        bool -- true if everything went well otherwise false
    """
    try:
        patient = \
            microservice_db[PATIENT_COLLECTION].update_one(
                query, document)
        return True
    except Exception as identifier:
        return False


def page_entry_exist(pipeline):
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
        return len(list(current_page_id))
    except Exception as e:
        return False
