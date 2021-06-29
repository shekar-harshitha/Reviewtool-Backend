from functools import lru_cache
from bson import ObjectId
from constants import *
from manage import microservice_db
from logger import BaseLogger

logger = BaseLogger("Workflow Controller")

@lru_cache
def workflow_id_from_workflow_collection(label):
    """This function will retrieve data from workflow  collection against label

    Arguments:
        label  -- label value in workflow collection
    """
    try:
        workflow_id = microservice_db[STAGES_COLLECTION].find_one(
            {
                LABEL: label
            },
            {
                MONGO_ID: 1
            }
        )
        return workflow_id
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None


@lru_cache
def get_workflow_by_id(workflow_id) -> dict or None:
    """This function will retrieve data from workflow  collection

    Arguments:
        workflow_id  -- id value in workflow collection
    """
    try:
        workflow = microservice_db[STAGES_COLLECTION].find_one({MONGO_ID: workflow_id})
        return workflow
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None


@lru_cache
def validate_workflow_id(_id) -> bool:
    """This function will validate the workflow id

    Arguments:
        label - label value in workflow collection
    """
    try:
        workflow_id = microservice_db[STAGES_COLLECTION].find_one(
            {
                MONGO_ID: ObjectId(_id)
            },
            {
                MONGO_ID: 1
            }
        )
        if workflow_id:
            return True
    except Exception as error:
        logger.error(str(error))
        return False
