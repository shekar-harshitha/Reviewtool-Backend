from datetime import timedelta

from flask import jsonify, make_response, Request
from flask_api import status
from flask_jwt_extended import create_access_token
from logger import WorkflowManagementViewLogger as logger
import workflow_mangement_view.constants as const
from workflow_mangement_view.models import update_assignee_model
from workflow_mangement_view.models import update_state_model
from workflow_mangement_view.models import update_comment_model
from workflow_mangement_view.models import make_medical_charts
from workflow_mangement_view.models import update_attestation_model
from workflow_mangement_view.models import update_time_to_review_model
from constants import *
from manage import app
from manage import bcrypt
from bson.objectid import ObjectId
import json
import datetime


# UPDTAE ASSIGNEE
def update_assignee_view(request, patientId):
    """
    This function updtaes assignee in the document in workflow-management-view collection based on given patientID and state.
    :param: request body, patientId to filter, year to filter
    :return: success or failure message
    """

    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    try:
        userId = payload[const.USER_ID]
        state = payload[const.STATE]
        assigned_date = datetime.datetime.today().strftime('%Y-%m-%d')

    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    if userId == "" or state == "" or assigned_date == "" or patientId == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND)

    updated_assignee = update_assignee_model(
        {
            const.PATIENT_MSID: ObjectId(patientId),
            const.STATEHISTORY_STATE: ObjectId(state)
        },
        {
            "$set": {
                const.STATEHISTORY_SET_ASSIGNEE: ObjectId(userId),
                const.STATEHISTORY_SET_ASSIGNED_DATE: assigned_date
            }
        }

    )

    # updated_assignee.raw_result['n'] returns the number of matched records/documemts
    if updated_assignee.raw_result['n'] == 0:
        updated_assignee = update_assignee_model(
            {
                const.PATIENT_MSID: ObjectId(patientId)
            },
            {
                "$push": {const.STATEHISTORY: {
                    const.STATE: ObjectId(state),
                    const.ASSIGNEE: ObjectId(userId),
                    const.ASSIGNED_DATE_MONGO_KEY: assigned_date,
                    const.TIME_STAMP_MONGO_KEY: datetime.datetime.now()
                }
                }
            }

        )

    if updated_assignee.raw_result['n'] == 0:
        logger.error("Invalid Patient ID provided.")
        return make_response(const.PATIENT_OR_STATE_INVALID, status.HTTP_404_NOT_FOUND)

    return (
        jsonify({"message": "assignee updated successfully"}),
        status.HTTP_200_OK,
    )
    logger.info('assignee updated successfully')


# UPDTAE STATE
def update_state_view(request, patientId):
    """
    This function updtaes stae in the document in workflow-management-view collection by either updating the timeStamp of already existed state or by adding a new state in the array object based on given patientID and state.
    :param: request body, patientId to filter
    :return: success or failure message
    """

    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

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
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    if state == "" or patientId == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND)

    if assignee == -1:
        result = update_state_model(
            {const.PATIENT_MSID: ObjectId(patientId), const.STATEHISTORY_STATE: {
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
                    patientId), const.STATEHISTORY_STATE: ObjectId(state)},
                {"$set": {const.STATEHISTORY_SET_TIMESTAMP: time_stamp}}
            )
    else:
        result = update_state_model(
            {const.PATIENT_MSID: ObjectId(patientId), const.STATEHISTORY_STATE: {
                "$ne": ObjectId(state)}},
            {
                "$push": {const.STATEHISTORY: {
                    const.STATE: ObjectId(state),
                    const.TIME_STAMP_MONGO_KEY: time_stamp,
                    const.ASSIGNED_DATE: assigned_date,
                    const.ASSIGNEE: assignee
                }
                }
            }
        )

        if result.matched_count == 0:
            updated_state = update_state_model(
                {const.PATIENT_MSID: ObjectId(
                    patientId), const.STATEHISTORY_STATE: ObjectId(state)},
                {"$set": {const.STATEHISTORY_SET_TIMESTAMP: time_stamp,
                const.STATEHISTORY_SET_ASSIGNED_DATE: assigned_date,
                const.STATEHISTORY_SET_ASSIGNEE: assignee}}
            )

    return (
        jsonify({"message": "state updated successfully"}),
        status.HTTP_200_OK,
    )
    logger.info('state updated successfully')


# UPDTAE COMMENT
def update_comment_view(request, patientId):
    """
    This function updtaes comment in the document in workflow-management-view collection based on given patientID.
    :param: request body, patientId to filter
    :return: success or failure message
    """

    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    try:
        comment = payload[const.COMMENTS]

    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    if comment == "" or patientId == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND)

    updated_comment = update_comment_model(
        {const.MONGO_ID: ObjectId(patientId)},
        {"$set": {const.COMMENT: comment}}
    )
    if updated_comment.raw_result['n'] == 0:
        logger.error("Invalid Patient ID provided.")
        return make_response(const.PATIENT_INVALID, status.HTTP_404_NOT_FOUND)

    return (
        jsonify({"message": "comment updated successfully"}),
        status.HTTP_200_OK,
    )
    logger.info('comment updated successfully')


#GetAllMedicalCharts
class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        return json.JSONEncoder.default(self, o)

def get_all_medical_charts(request):
    """
    This function get all the reocrds from collections and return in
    the form of medical charts
    """

    resp = make_medical_charts(request)

    resp = JSONEncoder().encode(resp)

    # logger.info(resp)
    return resp, status.HTTP_200_OK


# UPDTAE ATTESTATION
def update_attestation_view(request, patient_id):
    """
    This function updtaes comment in the document in workflow-management-view collection based on given patientID.
    :param: request body, patientId to filter
    :return: success or failure message
    """

    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    try:
        attestor = payload[const.ATTESTOR]
        attestation_state =payload[const.ATTESTATION_STATE]
        time_stamp = datetime.datetime.today()

    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    if attestor == "" or attestation_state == "" or patient_id == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND)

    attestation = {
        const.ATTESTATION_STATE: ObjectId(attestation_state),
        const.ATTESTOR: ObjectId(attestor),
        const.TIME_STAMP_MONGO_KEY: time_stamp
    }

    updated_attestation = update_attestation_model(
        {const.PATIENT_MSID: ObjectId(patient_id)},
        {"$set": {const.ATTESTATION: attestation}}
    )
    if updated_attestation.raw_result['n'] == 0:
        logger.error("Invalid Patient ID provided.")
        return make_response(const.PATIENT_INVALID, status.HTTP_404_NOT_FOUND)

    return (
        jsonify({"message": "attestation updated successfully"}),
        status.HTTP_200_OK,
    )
    logger.info('attestation updated successfully')


# ADD TIME TO REVIEW
def update_time_to_review_view(request, patient_id):
    """
    This function updtaes comment in the document in workflow-management-view collection based on given patientID.
    :param: request body, patientId to filter
    :return: success or failure message
    """

    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)

    try:
        reviewer = payload[const.USER_ID]
        time =payload[const.TIME]
    
    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_400_BAD_REQUEST
        )

    if reviewer == "" or time == "" or patient_id == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS, status.HTTP_400_BAD_REQUEST)

    time_to_review = {
        const.REVIEWER: ObjectId(reviewer),
        const.TIME: time
    }

    updated_time_to_review = update_time_to_review_model(
        {const.PATIENT_MSID: ObjectId(patient_id)},
        {"$set": {const.TIME_TO_REVIEW: time_to_review}}
    )
    if updated_time_to_review.raw_result['n'] == 0:
        logger.error("Invalid Patient ID provided.")
        return make_response(const.PATIENT_INVALID, status.HTTP_404_NOT_FOUND)

    return (
        jsonify({"message": "time to review added successfully"}),
        status.HTTP_200_OK,
    )
    logger.info('time to review added successfully')