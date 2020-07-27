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
        updateResult = db[constant.PATIENT_RECORD_COLLECTION].update_one(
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
        updateResult = db[constant.PATIENT_RECORD_COLLECTION].update_one(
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
        updateResult = db[constant.PATIENT_COLLECTION].update_one(
            query, values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating assignee against patient"
        )
        return None

# GetAllMedicalCharts


def make_medical_charts(status_id = None, chart_id = None):
    """
    This function queries the `Patient collection` in db to get Patient_ID
    and PDF_PAGES and Object_id on the basis of Object_id from `Patient Collections`
    it will get some attirbutes from ` Patient Record Status Collection`
    and make a medical charts
    """
    try:

        pipeline = [{const.LOOKUP:
                     {
                         'from': constant.PATIENT_RECORD_COLLECTION,
                         const.LOCALFIELD: const.MONGO_ID,
                         const.FORIEGN_FIELD: const.PATIENT_MSID,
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
                         const.PATIENT_ID: const.PUSH_PATIENT_ID,
                         const.PDF_PAGES: {
                             '$push': {
                                 '$ifNull': ['$' + const.PAGES, None]}
                         },

                         const.COMMENT: {
                             '$push': {
                                 '$ifNull': ['$' + const.COMMENT, None]}
                         },
                         const.ASSIGNEE: {
                             '$push': {
                                 '$ifNull': [const.OCR_CHARTS_STATEHISTORY_ASSIGNEE, None]}
                         },
                         const.STATE: {
                             '$push': {
                                 '$ifNull': [const.OCR_CHARTS_STATEHISTORY_STATE, None]}
                         },
                         const.ASSIGNED_DATE_MONGO_KEY: {
                             '$push': {
                                 '$ifNull': [const.OCR_CHARTS_STATEHISTORY_ASSIGNED_DATE, None]}}
                     }},
                    {const.PROJECT:
                     {const.PATIENT_ID: {const.ARRAY_ELEMENT_AT: ['$' + const.PATIENT_ID, 0]},
                      const.MONGO_ID: 1,
                      const.PDF_PAGES: {const.ARRAY_ELEMENT_AT: ['$' + const.PDF_PAGES, 0]},
                      const.ASSIGNED_DATE: {const.ARRAY_ELEMENT_AT: ['$' + const.ASSIGNED_DATE_MONGO_KEY, 0]},
                      const.STATE: {const.ARRAY_ELEMENT_AT: ['$' + const.STATE, 0]},
                      const.ASSIGNEED: {const.ARRAY_ELEMENT_AT: ['$' + const.ASSIGNEE, 0]},
                      const.COMMENT: {const.ARRAY_ELEMENT_AT: [
                          '$' + const.COMMENT, 0]}
                      }
                     }
                    ]
        if status_id != None:
            pipeline.append({ const.MATCH : { const.STATE : status_id } })
        if chart_id != None:
            pipeline.insert(0,{ const.MATCH : { const.MONGO_ID : chart_id }})
        charts = list(db[constant.PATIENT_COLLECTION].aggregate(pipeline))
        return_charts = []
        worlflow_ids = db.workflows.find(
            {const.LABEL : {'$in': const.IGNORE_STATES}}, {const.MONGO_ID: 1})
        worlflow_id = []
        for _id in worlflow_ids:
            worlflow_id.append(_id[const.MONGO_ID])
        for state in charts:
            if state[const.STATE] not in worlflow_id:
                return_charts.append(state)
        return return_charts
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None

def make_medical_charts_batch(batchID):
    """
    This function queries the `Patient collection` in db to get Patient_ID
    and PDF_PAGES and Object_id on the basis of Object_id from `Patient Collections`
    it will get some attirbutes from ` Patient Record Status Collection`
    and make a medical charts
    """
    try:

        pipeline = [{const.MATCH: {const.MONGO_ID: batchID}},
                    {const.LOOKUP:
                     {
                         'from': constant.PATIENT_COLLECTION,
                         const.LOCALFIELD: constant.PATIENT_COLLECTION + "." + const.PATIENT_OBJECT_ID,
                         const.FORIEGN_FIELD: const.MONGO_ID,
                         'as': const.OCR_CHARTS
                     }},
                     {const.UNWIND: '$' + const.OCR_CHARTS},
                     {const.LOOKUP:
                     {
                         'from': constant.PATIENT_RECORD_COLLECTION,
                         const.LOCALFIELD: const.OCR_CHARTS + "." + const.MONGO_ID,
                         const.FORIEGN_FIELD: const.PATIENT_MSID,
                         'as': const.RECORD_STATUS
                     }},
                    {const.UNWIND: '$' + const.RECORD_STATUS},
                    {const.UNWIND: '$' + const.RECORD_STATUS + "." + const.STATEHISTORY},
                    {const.SORT: {
                        const.OCR_CHARTS + "." + const.STATEHISTORY + "." + const.TIME_STAMP_MONGO_KEY: -1
                    }},
                    {const.GROUP:
                     {
                         const.MONGO_ID: '$' + const.OCR_CHARTS + "." + const.MONGO_ID,
                         const.BATCH_ID: {'$push': "$" + const.BATCH_ID},
                         const.ASSIGNEE: {
                             '$push': {
                                 '$ifNull': ['$' + const.RECORD_STATUS + "." + const.STATEHISTORY + "." + const.ASSIGNEE, None]}
                         },
                         const.ASSIGNED_DATE_MONGO_KEY: {
                             '$push': {
                                 '$ifNull': ['$' + const.RECORD_STATUS + "." + const.STATEHISTORY + "." + const.ASSIGNED_DATE_MONGO_KEY, None]}},
                        const.COMMENT: {
                             '$push': {
                                 '$ifNull': ['$' + const.OCR_CHARTS + "." + const.COMMENT, None]}
                         },
                         const.PDF_PAGES: {
                             '$push': {
                                 '$ifNull': ['$' + const.OCR_CHARTS + "." + const.PAGES, None]}
                         },
                         const.PATIENT_ID: {'$push': '$' + const.OCR_CHARTS + "." + const.PATIENTID},
                         const.STATE: {
                             '$push': {
                                 '$ifNull': ['$' + const.RECORD_STATUS + "." + const.STATEHISTORY + "." + const.STATE, None]}
                         },
                         const.PRIORITY: {"$push": '$' + const.PRIORITY},
                         const.TYPE: {'$push': "$" + const.TYPE}
                     }},
                    {const.PROJECT:
                     {
                        const.MONGO_ID: 1,
                        const.BATCH_ID: {const.ARRAY_ELEMENT_AT: ['$' + const.BATCH_ID, 0]}, 
                        const.ASSIGNEED: {const.ARRAY_ELEMENT_AT: ['$' + const.ASSIGNEE, 0]},
                        const.ASSIGNED_DATE: {const.ARRAY_ELEMENT_AT: ['$' + const.ASSIGNED_DATE_MONGO_KEY, 0]},
                        const.COMMENT: {const.ARRAY_ELEMENT_AT: ['$' + const.COMMENT, 0]},
                        const.PDF_PAGES: {const.ARRAY_ELEMENT_AT: ['$' + const.PDF_PAGES, 0]},
                        const.PATIENT_ID: {const.ARRAY_ELEMENT_AT: ['$' + const.PATIENT_ID, 0]},
                        const.STATE: {const.ARRAY_ELEMENT_AT: ['$' + const.STATE, -1]},
                        const.PRIORITY: {const.ARRAY_ELEMENT_AT: ['$' + const.PRIORITY, 0]},
                        const.TYPE: {const.ARRAY_ELEMENT_AT: ['$' + const.TYPE, 0]}
                     }
                    }
                    ]
        charts = list(db[constant.BATCHES_COLLECTION].aggregate(pipeline))
        return charts
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None

# GET STATUS ID FROM WORKFLOW COLLECTION
def get_status_id(status_str):
    try:
        status_id = db[constant.STAGES_COLLECTION].find({const.LABEL: status_str}, { constant.MONGO_ID: 1 })
        return list(status_id)[0].get(constant.MONGO_ID)
    except Exception:
        logger.exception(
            f"Exception occurred while looking for status id"
        )
        return None

# UPDTAE ATTESTATION
def update_attestation_model(query, values):
    """
    This function updates the comment with reference to particular patientID
    :param key_arg: query to match, values to update
    :return: updateResult object
    """

    try:
        updateResult = db[constant.PATIENT_RECORD_COLLECTION].update_one(
            query, values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating attestation against patient"
        )
        return None


# ADD TIME TO REVIEW
def update_time_to_review_model(query, values):
    """
    This function updates the comment with reference to particular patientID
    :param key_arg: query to match, values to update
    :return: updateResult object
    """

    try:
        updateResult = db[constant.PATIENT_RECORD_COLLECTION].update_one(
            query, values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating attestation against patient"
        )
        return None



#STANDARD FUNCTION

def is_entry_exist(query, collection_name):
    """
    This will check if collection entry exist against the given object id or not
    :param collection_name: collection to check
    :param query: query to check
    :return: object
    """
    try:
        collection_entry = db[collection_name].find_one(query)
        return collection_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None
