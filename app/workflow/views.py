import json
import boto3
from flask import jsonify, make_response
from flask_api import status
from constants import *
from workflow.constants import *
import workflow.models as models
from bson.objectid import ObjectId
from logger import WorkflowLogger as logger
from flask import abort

def get_workflow_id(label):
    """
        Get customers object id against label
    """
    try:
        customer_id = models.customer_id_from_workflow_collection(label)
        if customer_id:
            return_dict = {
                "workflow_object_id": str(customer_id["_id"])
            }
            return jsonify(return_dict), status.HTTP_200_OK

        return make_response(
            {
                ERROR: LABEL_NOT_FOUND
            }, status.HTTP_200_OK
        )
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                ERROR: INTERNAL_ERROR
            }, status.HTTP_500_INTERNAL_SERVER_ERROR
        )
