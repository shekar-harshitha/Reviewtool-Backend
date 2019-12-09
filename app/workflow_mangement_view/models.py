from typing import Dict
from logger import WorkflowManagementViewLogger as logger
import constants as const
from manage import microservice_db as db

#UPDTAE ASSIGNEE
def update_assignee_model(query, values):
    """
    This function updates the assugnee with reference to particular patientID and state
    :param key_arg: query to match, values to update
    :return: updateResult object
    """

    try:
        updateResult = db[const.PATIENT_RECORD_STATUS_COLLECTION].update_one(query, values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating assignee against patient"
        )
        return None


#UPDTAE STATE
def update_state_model(query, values):
    """
    This function updates the document in workflow-management-view collection by updating an object's attribute in the list
    :param key_arg: query to match, values to update
    :return: updateResult object
    """
    
    try:
        updateResult = db[const.PATIENT_RECORD_STATUS_COLLECTION].update_one(query, values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating assignee against patient"
        )
        return None


#UPDTAE COMMENT
def update_comment_model(query, values):
    """
    This function updates the comment with reference to particular patientID
    :param key_arg: query to match, values to update
    :return: updateResult object
    """

    try:
        updateResult = db[const.PATIENTS_COLLECTION].update_one(query, values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating assignee against patient"
        )
        return None