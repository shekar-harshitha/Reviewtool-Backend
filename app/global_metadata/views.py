from datetime import datetime, timedelta

import jwt
from bson.objectid import ObjectId
from flask import jsonify, make_response, Request
from flask_api import status
import json
import datetime
from bson.objectid import ObjectId

import global_metadata.constants as const
from constants import *
from manage import app
from global_metadata.models import get_customer, modify_global_metadata
from logger import GlobalMetadataLogger as logger
from manage import microservice_db


def upsert_global_metadata(request):
    """
    This function checks if the document exists in globalmetadata collection with the spec,
    it updates the upload date and patient count; else it inserts a new record
    :param: request body
    :return: globalmetadata collection object ID
    """
    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)
    try:
        customerID = payload[const.CUSTOMER_ID]
        uploadDate = payload[const.UPLOAD_DATE]
        year = payload[const.YEAR]
    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    if customerID == "" or uploadDate == "" or year == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND)

    customer_data = get_customer({const.MONGO_ID: ObjectId(customerID)})
    if not customer_data:
        logger.error("Invalid Customer ID provided.")
        return make_response(const.CUSTOMER_INVALID, status.HTTP_404_NOT_FOUND)

    result = modify_global_metadata(
        {const.CUST_ID: ObjectId(customerID), const.YEAR: year},
        {
            "$set": {const.UPLOAD_DATE: uploadDate},
            "$inc": {const.PATIENTS: 1},
            "$setOnInsert": {const.CREATED_DATE: datetime.datetime.today()},
        },
        True,
        {const.MONGO_ID: 1},  # project only id field
    )
    
    resp = {const.GLOBAL_MATADATA_OBJECT_ID: str(result[const.MONGO_ID])}
    logger.info('Global metadata upserted successfully')
    return jsonify(resp), status.HTTP_200_OK


def get_globalmetadata_id(patient_id):
    """
    This will return the globalmetadata_id
    :param patient_id: value for patient's object id
    :return: object id
    """
    try:
        patient_entry = \
            microservice_db[PATIENT_COLLECTION].find_one(
                {
                    MONGO_ID: ObjectId(patient_id)
                },
                {
                    MONGO_ID: 0, const.GLOBAL_METADATA_ATTRIBUTE: 1
                }
            )
        return patient_entry[const.GLOBAL_METADATA_ATTRIBUTE]
    except Exception as identifier:
        return False


def get_customer_id(globalmetadata_id):
    """
    This will return the customer_id
    :param globalmetadata_id: value for globalmetadata_id's object id
    :return: object id
    """
    try:
        globalmetadata_entry = \
            microservice_db[GLOBAL_METADATA_COLLECTION].find_one(
                {
                    MONGO_ID: ObjectId(globalmetadata_id)
                },
                {
                    MONGO_ID: 0, const.CUSTOMER_ATTRIBUTE: 1
                }
            )
        return globalmetadata_entry[const.CUSTOMER_ATTRIBUTE]
    except Exception as identifier:
        return False


def get_customer_name(customer_id):
    """
    This will return the customerName
    :param customer_id: value for customer_id's object id
    :return: Object
    """
    try:
        patient_entry = \
            microservice_db[CUSTOMERS_COLLECTION].find_one(
                {
                    MONGO_ID: ObjectId(customer_id)
                },
                {
                    MONGO_ID: 1, const.CUSTOMER_NAME_ATTRIBUTE: 1
                }
            )
        return patient_entry
    except Exception as identifier:
        return False


def get_customer_data(patient_id):
    """

    :param patient_id:
    :return:
    """

    globalmetadata_id = get_globalmetadata_id(patient_id)

    if globalmetadata_id:
        customer_id = get_customer_id(globalmetadata_id)
        if customer_id:
            customer_object = get_customer_name(customer_id)
            if customer_object:
                resp = {
                    MONGO_ID: str(customer_object[MONGO_ID]),
                    const.CUSTOMER_NAME: customer_object[const.CUSTOMER_NAME_ATTRIBUTE],
                }
                return jsonify(resp), status.HTTP_200_OK

    logger.error(const.INVALID_PARAMETERS)
    return make_response(const.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND)
