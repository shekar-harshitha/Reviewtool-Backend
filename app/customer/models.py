from bson.objectid import ObjectId
from constants import *
from manage import microservice_db
from logger import CustomerLogger as logger
import datetime
from bson import ObjectId


def data_from_customer_collection(customer_object_id):
    """This function will retrieve data from customer collection against customer object id

    Arguments:
        customer_object_id  -- Object id
    """
    try:
        customer_data = microservice_db[CUSTOMERS_COLLECTION].find({MONGO_ID:
                                                        ObjectId(customer_object_id)}, {MONGO_ID: 0})
        for data in customer_data:
            return data
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None
