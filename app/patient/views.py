import json
from datetime import datetime, timedelta
from bson.objectid import ObjectId
from flask import jsonify, make_response
from flask_api import status
from constants import *
from patient.constants import *
from manage import app
import patient.models as models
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
        global_metadata_id = payload[GLOBAL_METADATA_ID]
        local_metadata_id = payload[LOCAL_METADATA_ID]
        patient_id = payload[PATIENT_ID]
        year = payload[YEAR]
        s3_url = payload[S3_URL]
    except Exception as e:
        logger.error(str(e)+NOT_FOUND)
        return make_response(
            {ERROR: str(e)+NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    # check if against all the values we already have entries
    is_metadata_available = check_metadata_references()
    if is_metadata_available == GLOBAL_ENTRY_INVALID:
        logger.error("Invalid Global MetaData ID provided.")
        return make_response(GLOBAL_ENTRY_INVALID, status.HTTP_404_NOT_FOUND)
    elif is_metadata_available == LOCAL_ENTRY_INVALID:
        logger.error("Invalid Local MetaData ID provided.")
        return make_response(LOCAL_ENTRY_INVALID, status.HTTP_404_NOT_FOUND)


    # add patient entry in patient collection
    patient_object_id = add_patients()
    if not patient_object_id:
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_400_BAD_REQUEST)

    # update local metadata entry in local metadata collection
    local_metadata_object_id = update_local_metadata()
    if not local_metadata_object_id:
        return make_response(LOCAL_UPDATE_FAILED, status.HTTP_400_BAD_REQUEST)

    # add patient object id in global metadata collection
    global_meta_data_object_id = update_global_metadata()
    if not global_meta_data_object_id:
        return make_response(GLOBAL_UPDATE_FAILED, status.HTTP_400_BAD_REQUEST)

    # # add an entry with patient object id in patient record collection
    patient_record_object_id = add_patient_record_status()
    if not patient_record_object_id:
        return make_response(PATIENT_STATUS_FAILED, status.HTTP_400_BAD_REQUEST)

    resp = {PATIENT_ID: str(patient_object_id)}
    return jsonify(resp), status.HTTP_200_OK

def check_metadata_references():
    """
    This function check whether we have the references for
    the provided patient id.
    :return: True or error msg
    """
    global_entry_exist = models.is_global_metadata(
        {MONGO_ID: ObjectId(global_metadata_id)})
    if not global_entry_exist:

        return GLOBAL_ENTRY_INVALID

    local_entry_exist = models.is_local_metadata(
        {MONGO_ID: ObjectId(local_metadata_id)}
    )
    if not local_entry_exist:
        return LOCAL_ENTRY_INVALID

    return True

def add_patients():
    """
    This function adds patient's data to patients collection
    :return: None
    """
    patient_object_id = models.add_patient_data(
        {
            PATIENT_ID: patient_id,
            YEAR: year,
            S3_URL: s3_url
        }
    )
    if not patient_object_id:
        return False
    return True

def update_local_metadata():
    """
    This function updates local metadata with patient id
    :return: bool
    """
    local_metadata_object_id = models.update_local_metadata(
        {MONGO_ID: ObjectId(local_metadata_id)},
        {
            "$set": {PATIENT_ID: patient_object_id}
        },
        False,
        {MONGO_ID: 1}
    )
    if not local_metadata_object_id:
        return  False
    return True

def update_global_metadata():
    """
    This function updates global metadata with patientID
    :return: bool
    """
    global_meta_data_object_id = models.update_global_metadata(
        {MONGO_ID: ObjectId(global_metadata_id)},
        {'$push': {GLOBAL_PATIENT_LIST: {PATIENT_OBJECT_ID: patient_object_id}}}
    )
    if not global_meta_data_object_id:
        return False
    return True

def add_patient_record_status():
    """
    This function adds a entry in patient record status collection with
    patientID
    :return: bool
    """
    patient_record_object_id = models.add_patient_record_data(
        {PATIENT_MSID: patient_object_id}
    )
    if not patient_record_object_id:
        return False
    return True