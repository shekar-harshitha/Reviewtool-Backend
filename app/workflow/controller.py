from flask import request, Blueprint
from flask_jwt_extended import jwt_required
import constants as const
from workflow.views import get_workflow_id

workflow = Blueprint("workflow", __name__)


@workflow.route("/workflow-id/<label>", methods=[const.GET])
def get_workflow(label):
    """
        This API will return workflow-id against label
    
    Returns:
        JSON -- workflow id
    """
    return get_workflow_id(label)
