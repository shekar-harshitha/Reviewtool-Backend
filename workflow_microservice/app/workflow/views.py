import urllib.parse
from functools import reduce

from flask import jsonify, make_response
from flask_api import status
from marshmallow import ValidationError

from app.service import service_wrapper
from logger import BaseLogger
from app.login_configurations.views import get_stages
from app.workflow.constants import *
import app.workflow.models as models
from logger import BaseLogger

logger = BaseLogger("Workflow Views")


@service_wrapper(logger=logger, msg='Get Workflow Id', details=['label'], throw=False, return_val=make_response(
    {ERROR: INTERNAL_ERROR}, status.HTTP_500_INTERNAL_SERVER_ERROR
))
def get_workflow_id(label):
    """
        Get workflow object id against label
    """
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


@service_wrapper(logger=logger, msg='Get Map of Workflows')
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


@service_wrapper(logger=logger, msg='Get Status Filter from Status', details=['workflow_status'])
def get_status_filter_from_status(workflow_status: str) -> list:
    """Gets status filter from status

    Args:
        workflow_status: the workflow status label or workflow status id

    Returns:
        list of valid status filters upon which to filter given initial status
    """
    # validate workflow_status is a valid workflow label or a valid workflow object id
    status_filter = None
    status_label = None
    workflow_labels_by_ids, workflow_ids_by_labels = get_map_of_workflows()
    # Get status label
    if workflow_status in VALID_WORKFLOW_STATUS:
        # validate workflow_status by label
        status_label = workflow_status
    elif workflow_status in workflow_labels_by_ids:
        # validate status by ObjectId
        status_label = workflow_labels_by_ids[workflow_status]
    elif workflow_status:
        raise ValidationError(f'status: {workflow_status} is not a valid status')
    # get filter options
    if status_label in VALID_VR_VALIDATION_STATUS:
        # filter based on VR Validation status
        status_filter = [
            workflow_ids_by_labels[workflow_label]
            for workflow_label in VALID_VR_VALIDATION_STATUS]
    elif status_label in VALID_FINAL_REVIEW_STATUS:
        status_filter = [
            workflow_ids_by_labels[workflow_label]
            for workflow_label in VALID_FINAL_REVIEW_STATUS]
        # filter based on Final Review status
    elif status_label in workflow_ids_by_labels:
        # filter based on provided status
        status_filter = [workflow_ids_by_labels[status_label]]
    return status_filter


@service_wrapper(logger=logger, msg='Get Status Filter Options from Status')
def get_status_filter_options_from_status(status_list: list) -> list:
    """
    Get all status options from list of status provided

    Status can be an id or a string.

    if status belongs to VR
        return {
            status: 'Waiting for VR Validation',
            label: 'VR Validation',
        },
    if status belongs to ICD
        return {
            status: 'Waiting for Final Review',
            label: 'Final Review',
        },

    else
        return {
            status: status,
            label: status,
        }
    Args:
        status_list: list of workflow labels or ids

    Returns:
        list of status options
    """
    vr_validations_found = False
    final_review_found = False
    status_as_labels = []
    status_filter_options = []

    workflow_labels_by_ids, workflow_ids_by_labels = get_map_of_workflows()

    # convert all ids to labels and store them in status_as_labels
    for workflow_status in status_list:
        # check if status is a valid status
        if workflow_status in VALID_WORKFLOW_STATUS:
            # validate workflow_status by label
            status_as_labels.append(workflow_status)
        # check if status is a valid status id and convert it to a status
        elif workflow_status in workflow_labels_by_ids:
            # validate status by ObjectId
            status_as_labels.append(workflow_labels_by_ids[workflow_status])
        elif workflow_status:
            raise ValidationError(f'status: {workflow_status} is not a valid status')

    # convert status as labels to status filter options
    for workflow_status in status_as_labels:

        if workflow_status in VALID_VR_VALIDATION_STATUS:
            # filter option on VR Validation status
            if not vr_validations_found:
                vr_validations_found = True
                status_filter_options.append({
                    "status": WAITING_FOR_VR_VALIDATION,
                    "label": 'VR Validation'
                })
            else:
                continue
        elif workflow_status in VALID_FINAL_REVIEW_STATUS and not final_review_found:
            # filter option on Final Review status
            if not final_review_found:
                final_review_found = True
                status_filter_options.append({
                    "status": WAITING_FOR_FINAL_REVIEW,
                    "label": 'Final Review'
                })
            else:
                continue
        elif workflow_status in workflow_ids_by_labels:
            # filter option on provided status
            status_filter_options.append({
                "status": workflow_status,
                "label": workflow_status
            })

    return status_filter_options
