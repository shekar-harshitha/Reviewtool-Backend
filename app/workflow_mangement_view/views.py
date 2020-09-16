from datetime import timedelta

from flask import jsonify, make_response, Request, Response
from flask_api import status
from flask_jwt_extended import create_access_token
from logger import WorkflowManagementViewLogger as logger
import workflow_mangement_view.constants as const
import authentication.constants as auth_const
from workflow_mangement_view.models import (
    update_assignee_model,
    update_state_model,
    update_comment_model,
    make_medical_charts,
    make_medical_charts_batch,
    update_attestation_model,
    update_time_to_review_model,
)
from constants import *
from manage import redis_client
from bson.objectid import ObjectId
import workflow_mangement_view.models as models
import json
import datetime


class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        return json.JSONEncoder.default(self, o)
        if isinstance(o, datetime):
            if o.utcoffset() is not None:
                o = o - o.utcoffset()
            return o.strftime("%Y-%m-%d")
        return json.JSONEncoder.default(self, o)


def get_all_medical_charts(user_id: ObjectId, user_type: str) -> (str, str):
    """
    Get all Medical Records.
    If user type is admin return all Medical_Records
    else return only Medical_Records assigned to the user.
    Args:
        user_id: current user id
        user_type: current users type

    Returns: ([Medical_Records], HTTP_STATUS)
    """
    resp = make_medical_charts()

    if user_type != auth_const.ADMIN:
        resp = list(filter(lambda chart: str(chart.get(const.ASSIGNEED)) == str(user_id), resp))

    resp = JSONEncoder().encode(resp)
    return resp, status.HTTP_200_OK


def get_medical_charts_by_status(status_id: str) -> (str, str):
    """
    Get Medical Records by status_id as Medical_Records
    Args:
        status_id: status_id to filter by

    Returns: ([Medical_Records], HTTP_STATUS)
    """
    try:
        status_id = ObjectId(status_id)
        resp = make_medical_charts(status_id=status_id)
        resp = JSONEncoder().encode(resp)
        return resp, status.HTTP_200_OK
    except Exception as e:
        return make_response({ERROR: str(e) + const.NOT_FOUND}, status.HTTP_500_INTERNAL_SERVER_ERROR)


def get_medical_charts_by_batch(batch_id: str) -> (str, str):
    """
    Get all Medical Records filtered by batch_id.
    Args:
        batch_id: batch_id to filter medical records by.

    Returns: ([Medical_Records], HTTP_STATUS)
    """
    try:
        batch_id = ObjectId(batch_id)
        resp = make_medical_charts_batch(batch_id)
        resp = JSONEncoder().encode(resp)
        return resp, status.HTTP_200_OK
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)


def get_medical_charts_by_chartid(medical_record_id: str) -> (str, str):
    """
    Get Medical Records from the patients collections by Medical Record id and return in
    the form of a medical Record.
    Args:
        medical_record_id: medical record id

    Returns: ([Medical_Records], HTTP_STATUS)
    """
    try:
        medical_record_id = ObjectId(medical_record_id)
        resp = make_medical_charts(chart_id=medical_record_id)
        resp = JSONEncoder().encode(resp)
        return resp, status.HTTP_200_OK
    except Exception as e:
        return make_response({ERROR: str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)


def update_assignee_view(request: Request, medical_record_id: str) -> (str, str):
    """
    Update the assignee of a Medical Record based on given patientID and state.
    Args:
        request: updateAssigneeRequest
        medical_record_id: id of patient to update.

    Returns: ([Medical_Records], HTTP_STATUS)
    """
    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)
    try:
        user_id = payload[const.USER_ID]
        state = payload[const.STATE]
        time_stamp = datetime.datetime.today()
        assigned_date = datetime.datetime.today().strftime('%Y-%m-%d')
    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_400_BAD_REQUEST
        )

    if state == "" or assigned_date == "" or medical_record_id == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS, status.HTTP_400_BAD_REQUEST)

    if user_id == "":
        modified_user_id = ""
    else:
        modified_user_id = ObjectId(user_id)

    updated_assignee = update_assignee_model(
        {
            const.PATIENT_MSID: ObjectId(medical_record_id),
            const.STATEHISTORY_STATE: ObjectId(state)
        },
        {
            "$set": {
                const.STATEHISTORY_SET_ASSIGNEE: modified_user_id,
                const.STATEHISTORY_SET_ASSIGNED_DATE: assigned_date
            }
        }

    )

    # updated_assignee.raw_result['n'] returns the number of matched records/documemts
    if updated_assignee.raw_result['n'] == 0:
        updated_assignee = update_assignee_model(
            {
                const.PATIENT_MSID: ObjectId(medical_record_id)
            },
            {
                "$push": {const.STATEHISTORY: {
                    const.STATE: ObjectId(state),
                    const.ASSIGNEE: modified_user_id,
                    const.ASSIGNED_DATE_MONGO_KEY: assigned_date,
                    const.TIME_STAMP_MONGO_KEY: datetime.datetime.now()
                }
                }
            }

        )

    if updated_assignee.raw_result['n'] == 0:
        logger.error("Invalid Patient ID provided.")
        return make_response(const.PATIENT_INVALID, status.HTTP_404_NOT_FOUND)

    logger.info('assignee updated successfully')
    if redis_client is not None:
        new_state = dict(payload)
        new_state[const.ASSIGNEE] = new_state.pop(const.USER_ID)
        new_state.update({'chart_id': medical_record_id})
        new_state.update({'time_stamp': time_stamp.timestamp()})
        redis_client.publish('chart', json.dumps(new_state))
    return make_response({const.ASSIGNED_DATE_MONGO_KEY: assigned_date}, status.HTTP_200_OK)


def update_attestation_view(request, medical_record_id):
    """
    Update the attestation of a Medical Record based on given patientID and state.
    Args:
        request: updateAttestationRequest
        medical_record_id: id of patient to update.

    Returns: ([Medical_Records], HTTP_STATUS)
    """
    validate_object_id_response = validate_object_id(medical_record_id, PATIENT_COLLECTION)

    if (validate_object_id_response != const.VALID):
        return validate_object_id_response

    if request.data == b"" or request.data == b"{}":
        logger.error(const.REQUEST_BODY_EMPTY[const.ERROR])
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)

    try:
        attestor = payload[const.ATTESTOR]
        attestation_state = payload[const.ATTESTATION_STATE]
        time_stamp = datetime.datetime.today()

    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_400_BAD_REQUEST
        )

    validate_object_id_response = validate_object_id(attestor, USERS_COLLECTION)
    if (validate_object_id_response != const.VALID):
        return validate_object_id_response

    validate_object_id_response = validate_object_id(attestation_state, STAGES_COLLECTION)
    if (validate_object_id_response != const.VALID):
        return validate_object_id_response

    if attestor == "" or attestation_state == "" or medical_record_id == "":
        logger.error(const.INVALID_PARAMETER_VALUES)
        return make_response(const.INVALID_PARAMETERS, status.HTTP_400_BAD_REQUEST)

    attestation = {
        const.ATTESTATION_STATE: ObjectId(attestation_state),
        const.ATTESTOR: ObjectId(attestor),
        const.TIME_STAMP_MONGO_KEY: time_stamp
    }

    updated_attestation = update_attestation_model(
        {const.PATIENT_MSID: ObjectId(medical_record_id)},
        {"$set": {const.ATTESTATION: attestation}}
    )
    if updated_attestation.raw_result['n'] == 0:
        logger.error(const.PATIENT_INVALID)
        return make_response(const.PATIENT_INVALID, status.HTTP_404_NOT_FOUND)

    logger.info(const.ATTESTATION_UPDATED_SUCCESSFULLY)
    return (
        jsonify({const.MESSAGE: const.ATTESTATION_UPDATED_SUCCESSFULLY}),
        status.HTTP_200_OK,
    )


def update_state_view(request: Request, medical_record_id: str) -> Response:
    """
    This function updates state in the document in workflow-management-view collection by
    either updating the timeStamp of already existed state or
    by adding a new state in the array object based on given patientID and state.
    Args:
        request: UpdateStateRequest
        medical_record_id: data base id
    Returns: Response
    """
    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)
    try:
        state = payload[const.STATE]
        time_stamp = datetime.datetime.today()
        assigned_date = datetime.datetime.today().strftime('%Y-%m-%d')
        if const.ASSIGNEE in payload:
            assignee = payload[const.ASSIGNEE]
        else:
            assignee = -1
    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response({const.ERROR: str(e)}, status.HTTP_400_BAD_REQUEST)

    if state == "" or medical_record_id == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS, status.HTTP_400_BAD_REQUEST)

    if assignee == -1:
        result = update_state_model(
            {const.PATIENT_MSID: ObjectId(medical_record_id), const.STATEHISTORY_STATE: {
                "$ne": ObjectId(state)}},
            {
                "$push": {const.STATEHISTORY: {
                    const.STATE: ObjectId(state),
                    const.TIME_STAMP_MONGO_KEY: time_stamp
                }
                }
            }
        )

        if result.matched_count == 0:
            updated_state = update_state_model(
                {const.PATIENT_MSID: ObjectId(
                    medical_record_id), const.STATEHISTORY_STATE: ObjectId(state)},
                {"$set": {const.STATEHISTORY_SET_TIMESTAMP: time_stamp}}
            )
    else:
        result = update_state_model(
            {const.PATIENT_MSID: ObjectId(medical_record_id), const.STATEHISTORY_STATE: {
                "$ne": ObjectId(state)}},
            {
                "$push": {const.STATEHISTORY: {
                    const.STATE: ObjectId(state),
                    const.TIME_STAMP_MONGO_KEY: time_stamp,
                    const.ASSIGNED_DATE_MONGO_KEY: assigned_date,
                    const.ASSIGNEE: ObjectId(assignee)
                }
                }
            }
        )

        if result.matched_count == 0:
            updated_state = update_state_model(
                {
                    const.PATIENT_MSID: ObjectId(medical_record_id),
                    const.STATEHISTORY_STATE: ObjectId(state)
                },
                {
                    "$set": {
                        const.STATEHISTORY_SET_TIMESTAMP: time_stamp,
                        const.STATEHISTORY_SET_ASSIGNED_DATE: assigned_date,
                        const.STATEHISTORY_SET_ASSIGNEE: ObjectId(assignee)
                    }
                }
            )

    logger.info('state updated successfully')
    if redis_client is not None:
        new_state = dict(payload)
        new_state.update({'chart_id': medical_record_id})
        new_state.update({'time_stamp': time_stamp.timestamp()})
        redis_client.publish('chart', json.dumps(new_state))
    return make_response({"message": "state updated successfully"}, status.HTTP_200_OK)


def update_comment_view(request: Request, medical_record_id: str) -> Response:
    """
    Updates comment of a given Medical Record.
    Args:
        request: UpdateCommentRequest
        medical_record_id: ID to update.

    Returns: Response
    """

    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    try:
        comment = payload[const.COMMENTS]
    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response({const.ERROR: str(e)}, status.HTTP_400_BAD_REQUEST)

    if medical_record_id == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS, status.HTTP_400_BAD_REQUEST)

    updated_comment = update_comment_model(
        {const.MONGO_ID: ObjectId(medical_record_id)},
        {"$set": {const.COMMENT: comment}}
    )
    if updated_comment.raw_result['n'] == 0:
        logger.error("Invalid Patient ID provided.")
        return make_response(const.PATIENT_INVALID, status.HTTP_404_NOT_FOUND)

    logger.info('comment updated successfully')
    return make_response({"message": "comment updated successfully"}, status.HTTP_200_OK)


def update_time_to_review_view(request: Request, medical_record_id: str) -> Response:
    """
     This function updates time to review in the document in workflow-management-view collection based on given patientID.
    :param: request body, patientId to filter
    :return: success or failure message
    Args:
        request: UpdateTimeToReviewRequest
        medical_record_id: ID to update

    Returns: Response
    """
    validate_object_id_response = validate_object_id(medical_record_id, PATIENT_COLLECTION)
    if (validate_object_id_response != const.VALID):
        return validate_object_id_response

    if request.data == b"" or request.data == b"{}":
        logger.error(const.REQUEST_BODY_EMPTY[const.ERROR])
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)

    try:
        reviewer = payload[const.USER_ID]
        time = payload[const.TIME]
    
    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_400_BAD_REQUEST
        )

    validate_object_id_response = validate_object_id(reviewer, USERS_COLLECTION)
    if (validate_object_id_response != const.VALID):
        return validate_object_id_response

    if reviewer == "" or time == "" or medical_record_id == "":
        logger.error(const.INVALID_PARAMETER_VALUES)
        return make_response(const.INVALID_PARAMETERS, status.HTTP_400_BAD_REQUEST)

    time_to_review = {
        const.REVIEWER: ObjectId(reviewer),
        const.TIME: time
    }

    updated_time_to_review = update_time_to_review_model(
        {const.PATIENT_MSID: ObjectId(medical_record_id)},
        {"$set": {const.TIME_TO_REVIEW: time_to_review}}
    )
    if updated_time_to_review.raw_result['n'] == 0:
        logger.error(const.PATIENT_INVALID)
        return make_response(const.PATIENT_INVALID, status.HTTP_404_NOT_FOUND)

    logger.info(const.TIME_TO_REVIEW_ADDED_SUCCESSFULLY)
    return make_response({const.MESSAGE: const.TIME_TO_REVIEW_ADDED_SUCCESSFULLY}, status.HTTP_200_OK)


def validate_object_id(str_id: str, collection) -> str or Response:
    """
    Validate str_id is a valid object id and can be found in the collection.
    Args:
        str_id: data base id.
        collection: Data base collection id belongs to.

    Returns: "valid" or Response
    """
    if not str_id or str_id == "":
        logger.error(const.PARAM_UNAVAILABLE)
        return make_response(const.PARAM_UNAVAILABLE,
                             status.HTTP_404_NOT_FOUND)

    object_id = make_object_id(str_id)
    if not object_id:
        return make_response(
            {const.MESSAGE: collection+": "+const.INVALID_OBJECT_ID[const.MESSAGE]},
            status.HTTP_400_BAD_REQUEST
        )

    is_object_exist = check_entity_reference(object_id, collection)

    if not is_object_exist:
        logger.error(
            collection+const.DATA_NOT_EXISTS[const.MESSAGE]
        )
        return make_response(
            {const.MESSAGE: collection+": "+const.DATA_NOT_EXISTS[const.MESSAGE]},
            status.HTTP_404_NOT_FOUND
        )

    return const.VALID


# STANDARD FUNCTION
def make_object_id(str_id):
    """
    This function converts string to an object id
    :param str_id: str to convert
    :return: object
    """
    try:
        object_id = ObjectId(str_id)
        return object_id
    except Exception as identifier:
        logger.error(str(identifier))
        return None


#STANDARD FUNCTION
def check_entity_reference(object_id, collection_name):
    """
    This function will check whether collection has an entry against
    provided patient object id

    :param collection_name: collection to check
    :param object_id: collection object id
    :return: bool
    """

    is_entry = models.is_entry_exist(
        query={MONGO_ID: object_id},
        collection_name=collection_name
    )
    return is_entry
