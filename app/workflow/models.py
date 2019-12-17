from bson.objectid import ObjectId
from constants import *
from workflow.constants import *
from manage import microservice_db
from logger import WorkflowLogger as logger
import datetime
from bson import ObjectId


def customer_id_from_workflow_collection(label):
    """This function will retrieve data from workflow  collection against label

    Arguments:
        label  -- label value in workflow collection
    """
    try:
        customer_id = microservice_db[STAGES_COLLECTION].find_one(
            {
                LABEL: label
            },
            {
                MONGO_ID: 1
            }
        )
        return customer_id
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None
