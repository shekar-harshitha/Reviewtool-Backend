from flask import request, Blueprint
from flask_jwt_extended import jwt_required, current_user, get_jwt_claims, get_jwt_identity

import constants as const
import authentication.constants as auth_const
from workflow_mangement_view.views import update_assignee_view
from workflow_mangement_view.views import update_state_view
from workflow_mangement_view.views import update_comment_view
from workflow_mangement_view.views import get_all_medical_charts
from workflow_mangement_view.views import update_time_to_review_view
from workflow_mangement_view.views import update_attestation_view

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
    user_id = get_jwt_identity()
    user_type = get_jwt_claims().get(auth_const.USER_TYPE)

    return get_all_medical_charts(request, user_id, user_type)


#UPDTAE STATE WITHOUT TOKEN
@update_workflow.route("/update-patient-state/<patientId>", methods=[const.PUT])
def update_patient_state(patientId):
    """
    API Call to update state for specific patient during OCR process which does not require token
    """
    return update_state_view(request, patientId)


#UPDTAE ATTESTATION
@update_workflow.route("/update-attestation/<patient_id>", methods=[const.PUT])
@jwt_required
def update_attestation(patient_id):
    """
    API Call to update state for specific patient
    """

    return update_attestation_view(request, patient_id)


#ADD TIME TO REVIEW
@update_workflow.route("/time-to-review/<patient_id>", methods=[const.PATCH])
@jwt_required
def update_time_to_review(patient_id):
    """
    API Call to update state for specific patient
    """

    return update_time_to_review_view(request, patient_id)