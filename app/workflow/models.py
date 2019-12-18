from constants import *
from workflow.constants import *
from manage import microservice_db
from logger import WorkflowLogger as logger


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
