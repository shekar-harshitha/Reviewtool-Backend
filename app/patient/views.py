from datetime import datetime, timedelta
from bson.objectid import ObjectId
from flask import jsonify, make_response, Request
from flask_api import status
import json
import patient.constants as const
from constants import *
from manage import app
from patient.models import *
from logger import PatientLogger as logger


def add_patient_data(request):
    """
        Adds patient data to patient collection, local meta data collection
        and global meta data collection. 
        Creates a relation with patient status collection.

    Arguments:
        request {JSON} -- arguments to add in patient collection
    Returns:
        JSON -- Patient collection object ID
    """

    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    # check for all the values
    try:
        global_metadata_id = payload[const.GLOBAL_METADATA_ID]
        local_metadata_id = payload[const.LOCAL_METADATA_ID]
        patient_id = payload[const.PATIENT_ID]
        year = payload[const.YEAR]
        s3_url = payload[const.S3_URL]
    except Exception as e:
        logger.error(str(e)+NOT_FOUND)
        return make_response(
            {ERROR: str(e)+NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )
    
    """
    # check if against all the values we already have entries
    global_entry_exist = is_global_metadata(
        {const.MONGO_ID: ObjectId(global_metadata_id)})
    if not global_entry_exist:
        logger.error("Invalid Global MetaData ID provided.")
        return make_response(const.GLOBAL_ENTRY_INVALID, status.HTTP_404_NOT_FOUND)

    local_entry_exist = is_local_metadata(
        {const.MONGO_ID: ObjectId(local_metadata_id)}
    )
    if not local_entry_exist:
        logger.error("Invalid Local MetaData ID provided.")
        return make_response(const.LOCAL_ENTRY_INVALID, status.HTTP_404_NOT_FOUND)
    """
    
    # add patient entry in patient collection
    patient_object_id = add_patient_data(
        {
            const.PATIENT_ID: patient_id,
            const.YEAR: year,
            const.S3_URL: s3_url
        }
    )
    
    """
    # update local metadata entry in local metadata collection
    local_metadata_object_id = update_local_metadata(
        {MONGO_ID: ObjectId(local_metadata_id)},
        {
            "$set": {const.PATIENT_ID: patient_object_id}
        },
        False,
        {MONGO_ID: 1}
    )

    # add patient object id in global metadata collection
    global_meta_data_object_id = update_global_metadata(
        {MONGO_ID: ObjectId(global_metadata_id)},
        {
            {'$push': {'Patients': {'$each': [patient_object_id]}}}
        }
    )

    # add an entry with patient object id in patient record collection
    patient_record_object_id = add_patient_record_data(
        {PATIENT_MSID: patient_object_id}
    )
    """
    resp = {const.PATIENT_ID: str(patient_object_id)}
    return jsonify(resp), status.HTTP_200_OK