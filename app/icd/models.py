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
