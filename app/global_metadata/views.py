import datetime
import json

from flask import jsonify, make_response
from flask_api import status

from bson.objectid import ObjectId

from constants import REQUEST_BODY_EMPTY, MONGO_ID
import global_metadata.constants as const
from global_metadata.models import get_customer, modify_global_metadata, \
    get_globalmetadata_id, \
    get_customer_id, get_customer_name
from logger import GlobalMetadataLogger as logger


def upsert_global_metadata(request):
    """
    This function checks if the document exists in globalmetadata collection with the spec,
    it updates the upload date and patient count; else it inserts a new record
    :param: request body
    :return: globalmetadata collection object ID
    """
    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)
    try:
        customerID = payload[const.CUSTOMER_ID]
        uploadDate = payload[const.UPLOAD_DATE]
        year = payload[const.YEAR]
    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_400_BAD_REQUEST
        )

    if customerID == "" or uploadDate == "" or year == "":
        logger.error(const.LOGGER_INVALID_PARAMS)
        return make_response(const.INVALID_PARAMETERS,
                             status.HTTP_400_BAD_REQUEST)

    try:
        customer_object_id = ObjectId(customerID)
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            const.INVALID_OBJECT_ID), status.HTTP_400_BAD_REQUEST

    customer_data = get_customer({const.MONGO_ID: customer_object_id})
    if not customer_data:
        return make_response(
            const.CUSTOMER_INVALID, status.HTTP_400_BAD_REQUEST)

    result = modify_global_metadata(
        {const.CUST_ID: customer_object_id, const.YEAR: int(year)},
        {
            "$set": {const.UPLOAD_DATE: uploadDate},
            "$inc": {const.PATIENTS: 1},
            "$setOnInsert": {const.CREATED_DATE: datetime.datetime.today()},
        },
        True,
        {const.MONGO_ID: 1},  # project only id field
    )

    resp = {const.GLOBAL_MATADATA_OBJECT_ID: str(result[const.MONGO_ID])}
    logger.info(const.LOGGER_GLOBAL_UPSERTED)
    return jsonify(resp), status.HTTP_200_OK


def get_customer_data(patient_id):
    """
    This method will get the patient_id and return the customer name in JSON response
    :param patient_id: value for patient's object id
    :return: customer name in JSON response if exists else error
    """
    try:
        patient_object_id = ObjectId(patient_id)
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            const.INVALID_OBJECT_ID
            ), status.HTTP_400_BAD_REQUEST

    globalmetadata_id = get_globalmetadata_id(patient_object_id)

    # Check if globalmetadata_id is found
    # if yes: get the customer_id
    if not globalmetadata_id:
        return make_response(
            const.PATIENT_ID_NOT_FOUND
            ), status.HTTP_404_NOT_FOUND
    customer_id = get_customer_id(globalmetadata_id)

    # Check if customer_id is found
    # if yes: get the customer name
    if not customer_id:
        return make_response(
            const.CUSTOMER_NOT_FOUND
            ), status.HTTP_404_NOT_FOUND
    customer_object = get_customer_name(customer_id)

    # Check if customer_name is found
    # if yes: return the customer name in json response
    if not customer_object:
        return make_response(
            const.CUSTOMER_NAME_NOT_FOUND
            ), status.HTTP_404_NOT_FOUND

    try:
        resp = {
            MONGO_ID: str(customer_object[MONGO_ID]),
            const.CUSTOMER_NAME: customer_object[const.CUSTOMER_NAME],
        }
        return jsonify(resp), status.HTTP_200_OK

    except Exception as identifier:
        logger.error(str(identifier))

        return make_response(
            const.INVALID_PARAMETERS
            ), status.HTTP_404_NOT_FOUND
