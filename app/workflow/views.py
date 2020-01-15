import json
import boto3
import urllib.parse
from flask import jsonify, make_response
from flask_api import status
from constants import *
from workflow.constants import *
import workflow.models as models
from bson.objectid import ObjectId
from logger import WorkflowLogger as logger

def get_workflow_id(label):
    """
        Get workflow object id against label
    """
    try:
        label = urllib.parse.unquote(label)
        workflow_id = models.workflow_id_from_workflow_collection(label)
        if workflow_id:
            return_dict = {
                WORKFLOW_OBJECT_ID: str(workflow_id[MONGO_ID])
            }
            return jsonify(return_dict), status.HTTP_200_OK

        return make_response(
            {
                ERROR: LABEL_NOT_FOUND
            }, status.HTTP_404_NOT_FOUND
        )
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                ERROR: INTERNAL_ERROR
            }, status.HTTP_500_INTERNAL_SERVER_ERROR
        )
