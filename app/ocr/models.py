import constants as const
from manage import microservice_db
from ocr.constants import PATIENT_COLLECTION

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
