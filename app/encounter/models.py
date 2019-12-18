from bson.objectid import ObjectId

import constants as const
import encounter.constants as encounter_const
import global_metadata.constants as global_metadata_const
from global_metadata.views import get_customer_id, get_customer_name
from manage import microservice_db
from logger import GlobalMetadataLogger as logger


def get_patient_information(patient_object_id):
    """
    This will return the customer_id
    :param globalmetadata_id: value for globalmetadata_id's object id
    :return: object id
    """
    try:
        patient_object_id = ObjectId(patient_object_id)

        patients_response = microservice_db[const.PATIENT_COLLECTION] \
            .find_one({const.MONGO_ID: patient_object_id})
        customer_id = get_customer_id(patients_response[encounter_const.GLOBAL_METADATA_ID])
        customers_response = get_customer_name(customer_id)

        patient_mapping = {
            encounter_const.PATIENT_NAME: encounter_const.PATIENT_NAME,
            encounter_const.DOB: encounter_const.DATE_OF_BIRTH
        }

        customer_mapping = {
            encounter_const.CUSTOMER_NAME: encounter_const.PROVIDER
        }

        patient_dict = {}

        for key in patient_mapping.keys():
            if key in patients_response:
                patient_dict[patient_mapping[key]] = patients_response[key]

        for key in customer_mapping.keys():
            if key in customers_response:
                patient_dict[customer_mapping[key]] = customers_response[key]

        return patient_dict

    except Exception as attribute:
        logger.error(str(attribute))
        return None

def get_encounters(patient_msid, patient_information):
    """
    This function queries the customer collection in db to get a particular customer which matches the key_arg
    :param key_arg: the filter criteria
    :return: dict object
    """
    try:
        encounters_list = []

        for encounter in microservice_db[const.ENCOUNTER_COLLECTION].find({const.PATIENT_MSID: patient_msid}):
            encounter_mapping = {
                const.MONGO_ID: encounter_const.ENCOUNTER_OBJECT_ID,
                encounter_const.DOS: encounter_const.DATE_OF_SERVICE
            }

            encounter_dict = {}

            for key in encounter_mapping.keys():
                if key == const.MONGO_ID:
                    encounter_dict[encounter_mapping[key]] = str(encounter[key])
                elif key in encounter:
                    encounter_dict[encounter_mapping[key]] = encounter[key]

            encounter_dict.update(patient_information)
            encounters_list.append(encounter_dict)

        return encounters_list
    except Exception as identifier:
        logger.error(str(identifier))
        return None
