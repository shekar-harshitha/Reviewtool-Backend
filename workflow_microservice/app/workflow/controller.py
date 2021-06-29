from flask import Blueprint
import constants as const
from app.controller import controller_wrapper
from app.workflow.views import get_workflow_id
from logger import BaseLogger

logger = BaseLogger('Workflow Controller')

workflow = Blueprint("workflow", __name__)


@workflow.route("/workflow-id/<label>", methods=[const.GET])
@controller_wrapper(logger=logger, msg='Get Workflow', details=['label'])
def get_workflow(label):
    """
        This API will return workflow-id against label
    
    Returns:
        JSON -- workflow id
    """
    return get_workflow_id(label)
