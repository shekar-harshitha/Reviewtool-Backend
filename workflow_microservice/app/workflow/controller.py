from flask import Blueprint
import constants as const
from app.workflow.views import get_workflow_id

workflow = Blueprint("workflow", __name__)


@workflow.route("/workflow-id/<label>", methods=[const.GET])
def get_workflow(label):
    """
        This API will return workflow-id against label
    
    Returns:
        JSON -- workflow id
    """
    return get_workflow_id(label)
