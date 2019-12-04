from datetime import datetime, timedelta

import jwt
from bson.objectid import ObjectId
from flask import jsonify, make_response, Request
from flask_api import status
from manage import bcrypt
import json
import datetime

import local_metadata.constants as const
from constants import *
from manage import app
from local_metadata.models import get_global_metadata, add_local_metadata, update_global_metadata
from logger import LocalMetadataLogger as logger


def insert_local_metadata(request):
    """
    This function inserts the document in local metadata collection and adds the link to this document in global metadata collection
    :param: request body
    :return: localmetadata collection object ID
    """
    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)
    try:
        globalMetadataID = payload[const.GLOBAL_MATADATA_OBJECT_ID]
        year = payload[const.YEAR]
    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    if globalMetadataID == "" or year == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND)

    globalmetadata = get_global_metadata({const.MONGO_ID: ObjectId(globalMetadataID)})
    if not globalmetadata:
        logger.error("Invalid GlobalMetadata ID provided.")
        return make_response(const.GLOBAL_METADATA_ID_INVALID, status.HTTP_404_NOT_FOUND)

    result = add_local_metadata({const.GLOBAL_MATADATA_OBJECT_ID: ObjectId(globalMetadataID),
    const.CREATED_DATE: datetime.datetime.today(), const.YEAR: year})

    if result.acknowledged:
        logger.info("Local metadata added successfully.")

        update_global_metadata({const.MONGO_ID: ObjectId(globalMetadataID)},
        {
            "$push": {const.LOCAL_METADATA: {const.LOCAL_MATADATA_OBJECT_ID: result.inserted_id}}
        }
        )

        logger.info("Global metadata updated successfully with local metadata information")

    resp = {const.LOCAL_MATADATA_OBJECT_ID: str(result.inserted_id)}
    return jsonify(resp), status.HTTP_200_OK
