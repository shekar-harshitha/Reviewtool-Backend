from typing import Dict
from logger import WorkflowManagementViewLogger as logger
import constants as constant
import workflow_mangement_view.constants as const
from manage import microservice_db as db

# UPDTAE ASSIGNEE


def update_assignee_model(query, values):
    """
    This function updates the assugnee with reference to particular patientID and state
    :param key_arg: query to match, values to update
    :return: updateResult object
    """

    try:
        updateResult = db[constant.PATIENT_RECORD_STATUS_COLLECTION].update_one(
            query, values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating assignee against patient"
        )
        return None


# UPDTAE STATE
def update_state_model(query, values):
    """
    This function updates the document in workflow-management-view collection by updating an object's attribute in the list
    :param key_arg: query to match, values to update
    :return: updateResult object
    """

    try:
        updateResult = db[constant.PATIENT_RECORD_STATUS_COLLECTION].update_one(
            query, values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating assignee against patient"
        )
        return None


# UPDTAE COMMENT
def update_comment_model(query, values):
    """
    This function updates the comment with reference to particular patientID
    :param key_arg: query to match, values to update
    :return: updateResult object
    """

    try:
        updateResult = db[constant.PATIENTS_COLLECTION].update_one(
            query, values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating assignee against patient"
        )
        return None

# GetAllMedicalCharts


def make_medical_charts(requests):
    """
    This function queries the `Patient collection` in db to get Patient_ID
    and PDF_PAGES and Object_id on the basis of Object_id from `Patient Collections`
    it will get some attirbutes from ` Patient Record Status Collection`
    and make a medical charts
    """
    try:

        pipeline = [{const.LOOKUP:
                     {
                         'from': constant.PATIENT_RECORD_STATUS_COLLECTION,
                         const.LOCALFIELD: const.MONGO_ID,
                         const.FORIEGN_FILED: const.PATIENT_MSID,
                         'as': const.OCR_CHARTS
                     }},
                    {const.UNWIND: '$' + const.OCR_CHARTS},
                    {const.UNWIND: const.OCR_CHARTS_STATEHISTORY},
                    {const.SORT: {
                        const.OCR_CHARTS_STATEHISTORY_TIME: -1
                    }},
                    # {'$limit':1},
                    {const.GROUP:
                     {
                         const.MONGO_ID: '$' + const.MONGO_ID,
                         const.PDF_PAGES: const.PUSH_PDF,
                         const.PATIENT_ID: const.PUSH_PATIENT_ID,
                         const.COMMENT: {'$push': '$' +const.COMMENT},
                         const.HISTORY: {
                             const.PUSH: const.OCR_CHARTS_STATEHISTORY}
                     }},
                    {const.PROJECT:
                     {const.PATIENT_ID: {const.ARRAY_ELEMENT_AT: ['$' + const.PATIENT_ID, 0]},
                         const.MONGO_ID: 1,
                         const.PDF_PAGES: {const.ARRAY_ELEMENT_AT: ['$' + const.PDF_PAGES, 0]},
                         const.ASSIGNED_DATE: {const.ARRAY_ELEMENT_AT: ['$' + const.HISTORY_ASSIGNED_DATE, 0]},
                         const.STATE: {const.ARRAY_ELEMENT_AT: ['$' + const.HISTORY_STATE, 0]},
                         const.ASSIGNEED: {const.ARRAY_ELEMENT_AT: ['$' + const.HISTORY_ASSIGNEE, 0]},
                      const.COMMENT: {const.ARRAY_ELEMENT_AT: [
                          '$' + const.COMMENT, 0]}
                      }
                     },
                    ]
        # logger.info(pipeline)
        result = list(db[constant.PATIENTS_COLLECTION].aggregate(pipeline))
        return result
    except Exception as e:
        logger.exception("Exception Occured: ")
        return e
