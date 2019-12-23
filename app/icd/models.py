"""
This model is for ICD related APIs
"""
from manage import microservice_db
import constants as microservice_constants
import icd.constants as app_constants
from logger import ICDLogger as logger


def add_icd_code(encounter_object_id, icd_object):
    """
    This methods interacts with the database and adds the icd code object
    against the given encounter_id
    :param encounter_object_id:
    :param icd_object: dict contains the request data
    :return: bool for success or failure
    """
    try:
        response = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION].update(
                {
                    microservice_constants.MONGO_ID: encounter_object_id
                },
                {
                    microservice_constants.ADD_TO_SET:
                        {
                            app_constants.ICDS: icd_object
                        }
                }
            )
        if response["updatedExisting"]:
            return microservice_constants.ONE
        return microservice_constants.TWO
    except Exception as identifier:
        logger.error(str(identifier))
        return microservice_constants.ZERO


def icd_id_exists(encounter_object_id, icd_code_object_id):
    """
    This method interacts with the database to check if the icd code object
    exists in the specified encounter object
    :param encounter_object_id: object_id of encounter
    :param icd_code_object_id: object_id of icd
    :return:
    """
    try:
        icd_code = microservice_db[microservice_constants.ENCOUNTER_COLLECTION].find_one(
            {
                microservice_constants.MONGO_ID: encounter_object_id,
                f"{app_constants.ICDS}.{microservice_constants.MONGO_ID}": icd_code_object_id
            }
        )
        return icd_code
    except Exception as identifier:
        logger.error(str(identifier))

    return False


def encounter_id_exists(object_id):
    """
    This method interacts with the database to verify if the object exists
    for the object_id in the collection
    :param object_id: object_id of encounter
    :return: bool
    """
    try:
        encounters_count = microservice_db[microservice_constants.ENCOUNTER_COLLECTION].find(
            {
                microservice_constants.MONGO_ID: object_id
            }
        ).count()
        if encounters_count:
            return True
    except Exception as identifier:
        logger.error(str(identifier))

    return False


def get_icd_codes(object_id):
    """
    This method interacts with the database and retrieves the ICD codes for
    the given encounter_id
    :param object_id: ObjectId for encounter
    :return: list of ICD code objects
    """
    icd_codes_list = list()
    try:
        cursor = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION].find_one(
                {
                    microservice_constants.MONGO_ID: object_id,
                    f"{app_constants.ICDS}.{microservice_constants.DELETED}": False
                },
                {
                    microservice_constants.MONGO_ID: 0,
                    app_constants.ICDS: 1
                }
            )

        for item in cursor[app_constants.ICDS]:
            item[microservice_constants.ICD_ID] = str(item[microservice_constants.MONGO_ID])
            if item[microservice_constants.MONGO_ID]:
                del item[microservice_constants.MONGO_ID]
            icd_codes_list.append(item)

    except Exception as identifier:
        logger.error(str(identifier))

    return icd_codes_list


def soft_delete_icd_code(encounter_object_id, icd_code_object_id):
    """
    This method interacts with the database and deletes the icd code object
    for the icd_code_object_id in the encounter
    object specified by the
    encounter_object_id
    :param encounter_object_id: ObjectId of encounter
    :param icd_code_object_id: ObjectId of icd
    :return: bool for success or failure
    """
    try:
        mongo_response = microservice_db[microservice_constants.ENCOUNTER_COLLECTION].update(
            {
                microservice_constants.MONGO_ID: encounter_object_id,
                f"{app_constants.ICDS}.{microservice_constants.MONGO_ID}": icd_code_object_id
            },
            {
                microservice_constants.SET: {
                    f"{app_constants.ICDS}."
                    f"{microservice_constants.POSITIONAL_OPERATOR}."
                    f"{microservice_constants.DELETED}": True
                }
            }
        )
        print(mongo_response)
    except Exception as identifier:
        logger.error(str(identifier))
        return False
    return True
