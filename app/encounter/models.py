import constants as microservice_constants
from manage import microservice_db
from logger import EncounterLogger as logger


def is_patient(key_arg):
    """
    This will check if patient exist against the patient_id or not
    :param key_arg: key value pair for patient's object id
    :return: object
    """
    try:
        patient_entry = \
            microservice_db[microservice_constants.PATIENT_COLLECTION].find_one(
                key_arg)
        return patient_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None
