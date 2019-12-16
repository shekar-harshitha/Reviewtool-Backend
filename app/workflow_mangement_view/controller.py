from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as const
from workflow_mangement_view.views import update_assignee_view
from workflow_mangement_view.views import update_state_view
from workflow_mangement_view.views import update_comment_view
from workflow_mangement_view.views import get_all_medical_charts

#UPDTAE ASSIGNEE
update_workflow = Blueprint("view", __name__)

@update_workflow.route("/update-assignee/<patientId>", methods=[const.PATCH])
@jwt_required
def update_assignee(patientId):
    """
    API Call to update assignee for specific patient
    """
    
    return update_assignee_view(request, patientId)


#UPDTAE STATE
@update_workflow.route("/update-state/<patientId>", methods=[const.PUT])
@jwt_required
def update_state(patientId):
    """
    API Call to update state for specific patient
    """

    return update_state_view(request, patientId)


#UPDTAE COMMENT
@update_workflow.route("/update-comments/<patientId>", methods=[const.PUT])
@jwt_required
def update_comment(patientId):
    """
    API Call to update comment for specific patient
    """

    return update_comment_view(request, patientId)


@update_workflow.route("/get-charts", methods=[const.GET])
@jwt_required
def medical_charts():
    """
    API Call to upsert the global metadata collection
    """
    return get_all_medical_charts(request)


#UPDTAE STATE FOR OCR WITHOUT TOKEN
@update_workflow.route("/update-state-ocr/<patientId>", methods=[const.PUT])
def update_state_ocr(patientId):
    """
    API Call to update state for specific patient during OCR process which does not require token
    """

    return update_state_view(request, patientId)