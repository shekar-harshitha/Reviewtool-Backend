from flask import request, Blueprint
from flask_jwt_extended import jwt_required, current_user, get_jwt_claims, get_jwt_identity
from manage import admin_required
import constants as const
import authentication.constants as auth_const
from workflow_mangement_view.views import (
    update_assignee_view, 
    update_state_view, 
    update_comment_view, 
    get_all_medical_charts, 
    update_time_to_review_view,
    update_attestation_view,
    get_medical_charts_by_status,
    get_medical_charts_by_batch,
    get_medical_charts_by_chartid
)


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

    return get_all_medical_charts(user_id, user_type)

@update_workflow.route("/get-charts-status/<status_id>", methods=[const.GET])
@jwt_required
@admin_required
def medical_charts_status(status_id):
    """
    API Call to look up the charts with the given status
    """
    return get_medical_charts_by_status(status_id)

@update_workflow.route("/get-charts-batch/<batch_id>", methods=[const.GET])
@jwt_required
@admin_required
def medical_charts_batch(batch_id):
    """
    API Call to look up the charts with the given batch
    """
    return get_medical_charts_by_batch(batch_id)


@update_workflow.route("/get-chart/<chart_id>", methods=[const.GET])
@jwt_required
@admin_required
def medical_charts_chartid(chart_id):
    """
    API Call to look up the charts with the given patient id
    """
    return get_medical_charts_by_chartid(chart_id)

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