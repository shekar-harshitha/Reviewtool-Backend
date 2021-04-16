import urllib.parse
from functools import reduce

from flask import jsonify, make_response
from flask_api import status

from app.login_configurations.views import get_stages
from app.workflow.constants import *
import app.workflow.models as models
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


def get_map_of_workflows() -> (dict, dict):
    """
    Get Workflow by id and by labels

    TODO: 26624 Figure out how to cache these results as they should never change after server start up.

    Returns:
        (workflow_labels_by_ids, workflow_ids_by_labels)
    """
    stages = get_stages()

    def reduce_workflow_label_by_id(acc, stage):
        """
        Reduce workflow stages to a map of <Workflow Id>:<label>

        Args:
            acc: accumulator of stages
            stage: current stages to add to accumulator

        Returns:
            accumulator
        """
        acc[stage['id']] = stage['label']
        return acc

    def reduce_workflow_id_by_label(acc, stage):
        """
        Reduce workflow stages to a map of <label>:<Workflow Id>

        Args:
            acc: accumulator of stages
            stage: current stages to add to accumulator

        Returns:
            accumulator
        """
        acc[stage['label']] = stage['id']
        return acc

    workflow_label_by_id_map = reduce(reduce_workflow_label_by_id, stages, {})
    workflow_id_by_label_map = reduce(reduce_workflow_id_by_label, stages, {})

    return workflow_label_by_id_map, workflow_id_by_label_map
