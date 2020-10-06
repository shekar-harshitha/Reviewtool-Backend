from bson.objectid import ObjectId
from bson.errors import InvalidId
from marshmallow import ValidationError
from logger import WorkflowManagementViewLogger as logger
import constants as constant
import workflow_mangement_view.constants as const
from manage import microservice_db as db
from pymongo.results import UpdateResult


# GetAllMedicalCharts
def make_medical_charts(status_id: ObjectId = None, chart_id: ObjectId = None) -> list or None:
    """
    queries the `Patients collection` for all patients, We then query the
    'Patient Record Status collection' based on the <_id>, We then query the 'Batch collection' based on
    <batch_id>. This method also allows filtering based on <status_id> or <chart_id>

    Args:
        status_id: status id of medical charts to sort by
        chart_id: Medical_Record id to sort by

    Returns:[{
        "_id": "String as patients._id",
        "patientId": "String",
        "numberOfPages": int,
        "assigned_date": "string",
        "state": "String as state._id",
        "assigned": "string",
        "comment": "string",
        "priority": "string",
        "type": "string",
        "batchName": "String"
    }]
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
                    {const.LOOKUP:
                    {
                        'from': constant.BATCHES_COLLECTION,
                        const.LOCALFIELD: const.BATCH_ID,
                        const.FORIEGN_FIELD: const.MONGO_ID,
                        'as': constant.BATCHES_COLLECTION
                    }},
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
                                 '$ifNull': [const.OCR_CHARTS_STATEHISTORY_ASSIGNED_DATE, None]}},
                         const.PRIORITY: {"$push": '$' + constant.BATCHES_COLLECTION + "." + const.PRIORITY},
                         const.TYPE: {"$push": '$' + constant.BATCHES_COLLECTION + "." + const.TYPE},
                         const.BATCHID: {'$push': "$" + constant.BATCHES_COLLECTION + "." + const.BATCHID},
                     }},
                    {const.PROJECT:
                     {const.PATIENT_ID: {const.ARRAY_ELEMENT_AT: ['$' + const.PATIENT_ID, 0]},
                      const.MONGO_ID: 1,
                      const.PDF_PAGES: {const.ARRAY_ELEMENT_AT: ['$' + const.PDF_PAGES, 0]},
                      const.ASSIGNED_DATE: {const.ARRAY_ELEMENT_AT: ['$' + const.ASSIGNED_DATE_MONGO_KEY, 0]},
                      const.STATE: {const.ARRAY_ELEMENT_AT: ['$' + const.STATE, 0]},
                      const.ASSIGNEED: {const.ARRAY_ELEMENT_AT: ['$' + const.ASSIGNEE, 0]},
                      const.COMMENT: {const.ARRAY_ELEMENT_AT: [
                          '$' + const.COMMENT, 0]},
                      const.PRIORITY: {const.ARRAY_ELEMENT_AT: [{
                          const.ARRAY_ELEMENT_AT: ['$' + const.PRIORITY, 0]},
                      0]},
                      const.TYPE: {
                          const.ARRAY_ELEMENT_AT: [{
                              const.ARRAY_ELEMENT_AT: ['$' + const.TYPE, 0]},
                      0]},
                      const.BATCHNAME: {
                          const.ARRAY_ELEMENT_AT: [
                               {const.ARRAY_ELEMENT_AT: ['$' + const.BATCHID, 0]},
                      0]}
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


def make_medical_charts_batch(batch_id: ObjectId) -> list or None:
    """
    This function queries the `Batches collection` based on the given <batchID>, We then query the 'Patients collection'
    based on the <patients.patientObjectId>, We then query the 'Patient Record Status collection' based on
    <patients._id>.

    Args:
        batch_id: id to filter by

    Returns:[{
        "_id": "String as patients._id",
        "batchName": "String",
        "assigned": null,
        "assigned_date": null,
        "comment": "String",
        "numberOfPages": int,
        "patientId": "String",
        "state": "String as state._id",
        "priority": "String",
        "type": "String"
    }]
    """
    try:

        pipeline = [{const.MATCH: {const.MONGO_ID: batch_id}},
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
                        const.RECORD_STATUS + "." + const.STATEHISTORY + "." + const.TIME_STAMP_MONGO_KEY: -1
                    }},
                    {const.GROUP:
                     {
                         const.MONGO_ID: '$' + const.OCR_CHARTS + "." + const.MONGO_ID,
                         const.COMMENT: {
                             '$push': {
                                 '$ifNull': ['$' + const.OCR_CHARTS + "." + const.COMMENT, None]}
                         },
                         const.PDF_PAGES: {
                             '$push': {
                                 '$ifNull': ['$' + const.OCR_CHARTS + "." + const.PAGES, None]}
                         },
                         const.PATIENT_ID: {'$push': '$' + const.OCR_CHARTS + "." + const.PATIENTID},
                         const.BATCHID: {'$push': "$" + const.BATCHID},
                         const.ASSIGNEE: {
                             '$push': {
                                 '$ifNull': [
                                     '$' + const.RECORD_STATUS + "." + const.STATEHISTORY + "." + const.ASSIGNEE, None]}
                         },
                         const.ASSIGNED_DATE_MONGO_KEY: {
                             '$push': {
                                 '$ifNull': [
                                     '$' + const.RECORD_STATUS + "." + const.STATEHISTORY + "." + const.ASSIGNED_DATE_MONGO_KEY,
                                     None]}},
                         const.STATE: {
                             '$push': {
                                 '$ifNull': ['$' + const.RECORD_STATUS + "." + const.STATEHISTORY + "." + const.STATE,
                                             None]}
                         },
                         const.PRIORITY: {"$push": '$' + const.PRIORITY},
                         const.TYPE: {'$push': "$" + const.TYPE}
                     }},
                    {const.PROJECT:
                     {
                        const.MONGO_ID: 1,
                        const.BATCHNAME: {const.ARRAY_ELEMENT_AT: ['$' + const.BATCHID, 0]},
                        const.ASSIGNEED: {const.ARRAY_ELEMENT_AT: ['$' + const.ASSIGNEE, 0]},
                        const.ASSIGNED_DATE: {const.ARRAY_ELEMENT_AT: ['$' + const.ASSIGNED_DATE_MONGO_KEY, 0]},
                        const.COMMENT: {const.ARRAY_ELEMENT_AT: ['$' + const.COMMENT, 0]},
                        const.PDF_PAGES: {const.ARRAY_ELEMENT_AT: ['$' + const.PDF_PAGES, 0]},
                        const.PATIENT_ID: {const.ARRAY_ELEMENT_AT: ['$' + const.PATIENT_ID, 0]},
                        const.STATE: {const.ARRAY_ELEMENT_AT: ['$' + const.STATE, 0]},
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


def update_assignee_model(query: dict, values: dict) -> (UpdateResult or None):
    """
    Update assignee model in the patientRecordStatus
    Args:
        query: query to match
        values: values to update

    Returns: UpdateResult or None
    """
    try:
        update_result = db[constant.PATIENT_RECORD_COLLECTION].update_one(
            query, values)

        return update_result
    except Exception:
        logger.exception(f"Exception occurred while updating assignee against patient")
        return None


def update_state_model(query: dict, values: dict) -> UpdateResult or None:
    """
    Updates the document in workflow-management-view collection
    by updating an object's attribute in the list

    Args:
        query: query to match
        values: values to update

    Returns: UpdateResult or None
    """

    try:
        update_result = db[constant.PATIENT_RECORD_COLLECTION].update_one(
            query, values)

        return update_result
    except Exception:
        logger.exception(
            f"Exception occurred while updating state against patient"
        )
        return None


def update_comment_model(query: dict, values: dict) -> UpdateResult or None:
    """
    Updates the comment with reference to particular patientID
    Args:
        query: query to match
        values: values to update

    Returns: UpdateResult or None
    """
    try:
        update_result = db[constant.PATIENT_COLLECTION].update_one(
            query, values)

        return update_result
    except Exception:
        logger.exception(
            f"Exception occurred while updating comment against patient"
        )
        return None


def update_attestation_model(query: dict, values: dict) -> UpdateResult or None:
    """
    Update the patientRecordStatus collection attestation field.
    Args:
        query: value to query the patientRecordStatus by.
        values: values to update patientRecordStatus record with.

    Returns: UpdateResult or None
    """

    try:
        update_result = db[constant.PATIENT_RECORD_COLLECTION].update_one(
            query, values)

        return update_result
    except Exception:
        logger.exception(
            f"Exception occurred while updating attestation against patient"
        )
        return None


def update_time_to_review_model(query: dict, values: dict) -> UpdateResult or None:
    """
    This function updates the comment with reference to particular patientID
    Args:
        query: value to query the patientRecordStatus by.
        values: values to update patientRecordStatus record with.

    Returns: UpdateResult or None
    """
    try:
        update_result = db[constant.PATIENT_RECORD_COLLECTION].update_one(
            query, values)

        return update_result
    except Exception:
        logger.exception(
            f"Exception occurred while updating time to review against patient"
        )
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


def is_valid_medical_record_id(medical_record_id: str, raise_exception: bool = False) -> bool:
    """Validate MedicalRecord id exist.

    Args:
        medical_record_id: data base id
        raise_exception: Defaults to None.
            If True will raise a ValidationError.

    Returns:
        True if the id is found. False if the id is NOT found.

    Raises:
        ValidationError({medical_record_id} is not a valid MedicalRecord id.)
    """
    try:
        medical_record_object_id = ObjectId(medical_record_id)
    except InvalidId:
        raise ValidationError(f"{medical_record_id} is not a valid MedicalRecord id.")

    is_valid = db[constant.PATIENT_COLLECTION].find(
        {const.MONGO_ID: medical_record_object_id},
        {constant.MONGO_ID: 1}
    )
    if is_valid.count():
        return True

    if raise_exception:
        raise ValidationError(f"{medical_record_id} is not a valid MedicalRecord id.")

    return False
