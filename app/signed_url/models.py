from constants import *
import signed_url.constants as const
from bson.objectid import ObjectId
from manage import microservice_db


def get_s3_url(patient_id):
    """
    This will check if patient exist against the patient_id or not
    :param patient_id: value for patient's object id
    :return: bool
    """
    try:
        patient_entry = \
            microservice_db[PATIENT_COLLECTION].find_one(
                {
                    MONGO_ID: ObjectId(patient_id)
                },
                {
                    MONGO_ID: 0, const.SIGNED_URL_ATTRIBUTE: 1
                }
            )
        return patient_entry[const.SIGNED_URL_ATTRIBUTE]
    except Exception as identifier:
        return False

