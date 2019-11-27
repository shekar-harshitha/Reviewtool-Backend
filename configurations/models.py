import configurations.constants as const
from constants import CONFIGURATION_COLLECTION
from manage import db


def get_service_configurations(service):
    """
    This function queries the configurations collection in db to get the requested service document
    :param service: the name of the service
    :return: dict object
    """
    return db[CONFIGURATION_COLLECTION].find_one({const.KEY_SERVICE: service})
