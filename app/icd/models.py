from manage import microservice_db
import constants as microservice_constants
import icd.constants as app_constants
from logger import ICDLogger as logger


def add_icd_code(encounter_object_id, icd_object):
    """
    This methods interacts with the database and adds the icd code object
    against the given encounter_id
    :param encounter_object_id:
    :param icd_object:
    :return: bool for success or failure
    """
    try:
        microservice_db[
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
    except Exception as identifier:
        logger.error(str(identifier))
        return False
    return True
