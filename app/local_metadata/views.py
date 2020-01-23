from datetime import datetime, timedelta

import jwt
from bson.objectid import ObjectId
from flask import jsonify, make_response, Request
from flask_api import status
import json
import datetime

import local_metadata.constants as const
from constants import *
from manage import app
from local_metadata.models import get_global_metadata, add_local_metadata, \
    update_global_metadata, get_local_metadata, update_local_metadata
from login_configurations.models import get_service_configurations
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
        return make_response(const.INVALID_PARAMETERS,
                             status.HTTP_404_NOT_FOUND)

    try:
        global_metadata_object_id = ObjectId(globalMetadataID)
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            const.INVALID_OBJECT_ID), status.HTTP_400_BAD_REQUEST

    globalmetadata = \
        get_global_metadata(
            {const.MONGO_ID: ObjectId(global_metadata_object_id)})
    if not globalmetadata:
        return make_response(const.GLOBAL_METADATA_ID_INVALID,
                             status.HTTP_404_NOT_FOUND)

    result = \
        add_local_metadata(
            {const.GLOBAL_MATADATA_OBJECT_ID: global_metadata_object_id,
             const.CREATED_DATE: datetime.datetime.today(), const.YEAR: int(year)})

    update_global_metadata_with_local(result, global_metadata_object_id)

    # if we have service in query params, update with service
    # in request, add local metadata id and service
    service = request.args.get(const.SERVICE)
    if service:
        payload = json.loads(request.data)
        payload[const.SERVICE] = service
        payload[const.LOCAL_MATADATA_OBJECT_ID] = str(result.inserted_id)
        request.data = json.dumps(payload)
        request.data = request.data.encode()

        update_local_metadata_service(request)

    resp = {const.LOCAL_MATADATA_OBJECT_ID: str(result.inserted_id)}
    return jsonify(resp), status.HTTP_200_OK


def update_global_metadata_with_local(result, globalMetadataID):
    """
    This function updates the global metadata collection with local metdata ID
    :param: result, globalMetadataID to update
    """
    if result.acknowledged:
        logger.info("Local metadata added successfully.")

        update_global_metadata({const.MONGO_ID: globalMetadataID},
                               {
                                   "$push": {const.LOCAL_METADATA: {
                                       const.LOCAL_MATADATA_OBJECT_ID: result.inserted_id}}
                               }
                               )

        logger.info(
            "Global metadata updated successfully with local metadata information")


def update_local_metadata_service(request):
    """
    This function updates the document in local metadata collection for the service
    :param: request body
    :return: service information
    """
    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)
    try:
        localMetadataID = payload[const.LOCAL_MATADATA_OBJECT_ID]
        service = payload[const.SERVICE]
    except Exception as e:
        logger.error(str(e) + const.NOT_FOUND)
        return make_response(
            {const.ERROR: str(e) + const.NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    if localMetadataID == "" or service == "":
        logger.error("Invalid parameter values.")
        return make_response(const.INVALID_PARAMETERS,
                             status.HTTP_404_NOT_FOUND)
    try:
        local_metadata_object_id = ObjectId(localMetadataID)
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            const.INVALID_OBJECT_ID), status.HTTP_400_BAD_REQUEST

    localmetadata = get_local_metadata(
        {const.MONGO_ID: local_metadata_object_id})
    if not localmetadata:
        return make_response(const.LOCAL_METADATA_ID_INVALID,
                             status.HTTP_404_NOT_FOUND)

    configs, version = getConfigurations(service)

    update_local_metadata_with_service(service, configs, localMetadataID,
                                       version)

    logger.info("Local metadata updated successfully with service information")

    resp = {const.SERVICE: service,
            const.VERSION: version,
            const.TIMESTAMP: datetime.datetime.today(),
            const.CONFIGURATIONS: configs}
    return jsonify(resp), status.HTTP_200_OK


def update_local_metadata_with_service(service, configs, localMetadataID,
                                       version):
    """
    This function updates the local metadata collection with the service
    :param: service, config list, localmetadata ID, version
    """
    stages_dict = {const.MONGO_ID: ObjectId(),
                   const.SERVICE: service,
                   const.VERSION: version,
                   const.TIMESTAMP: datetime.datetime.today(),
                   const.CONFIGURATIONS: configs}

    result = update_local_metadata({const.MONGO_ID: ObjectId(localMetadataID),
                                    const.STAGES + '.' + const.SERVICE: {
                                        "$ne": service}},
                                   {
                                       "$push": {const.STAGES: stages_dict}
                                   }
                                   )

    if result.matched_count == 0:
        update_local_metadata({const.MONGO_ID: ObjectId(localMetadataID),
                               const.STAGES + '.' + const.SERVICE: service},
                              {
                                  "$set": {
                                      const.STAGES + '.$.' + const.TIMESTAMP: datetime.datetime.today()}
                              }
                              )


def getConfigurations(service):
    """
    This function return the configurations against a service
    :param: service
    :return: list of configurations
    """
    configurations = get_service_configurations({const.SERVICE: service})
    version = ""
    if not configurations:
        logger.info("No configurations found against service: " + service)
        return [], version
    else:
        return [configurations[const.CONFIGURATIONS]], configurations[
            const.VERSION] if const.VERSION in configurations else version
