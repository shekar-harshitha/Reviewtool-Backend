from flask import request, Blueprint
from flask_jwt_extended import jwt_required

import constants as microservice_constants
from encounter.views import (
    get_patient_encounters,
    initialize_encounter,
    initialize_encounter_finalreviewtool,
    update_encounter_finalreviewtool,
    update_encounter_end_position,
    get_encounter_attestations,
    add_dos_encounters,
    attestation_verification_view,
    get_nlp_data,
    deletion_encounter,
    update_attestation_view,
    get_last_dos_boundary,
    get_patient_encounters_attestation
)
import encounter.constants as app_constants


encounter = Blueprint(app_constants.BLUEPRINT_NAME, __name__)


@encounter.route("/add/<patient_object_id>", methods=[microservice_constants.PUT])
def add_encounter(patient_object_id):
    """
    This API will add encounter in encounter collection with the given dos
    boundary id and startPageId
    :param patient_object_id: this is patient object id which is referenced
    in encounter collection
    :return: JSON
    """
    return initialize_encounter(request, patient_object_id)


@encounter.route(
    "/final-review-tool/add/<patient_object_id>", methods=[microservice_constants.PUT]
)
@jwt_required
def add_encounter_finalreviewtool(patient_object_id):
    """
    This API will add encounter in encounter collection with the given dos, dob,
    patient_name and provider.
    :param patient_object_id: this is patient object id which is referenced
    in encounter collection
    :return: JSON
    """
    return initialize_encounter_finalreviewtool(request, patient_object_id)


@encounter.route(
    "/final-review-tool/update/<encounter_object_id>",
    methods=[microservice_constants.PUT],
)
@jwt_required
def update_encounter_finalreviewtool_view(encounter_object_id):
    """
    This API will update encounter in encounter collection with the given dos, dob,
    patient_name and provider.
    :param encounter_object_id: this is encounter object id which is referenced
    in encounter collection
    :return: JSON
    """
    return update_encounter_finalreviewtool(request, encounter_object_id)


@encounter.route("/last/<patient_object_id>", methods=[microservice_constants.GET])
@jwt_required
def get_encounters_last_dos_boundary(patient_object_id):
    """
    This API will get max dos_boundary_id from encounter collection against
    the provided PatientObjectId.
    :param patient_object_id: this is patient object id which is referenced
    in encounter collection
    :return: Response
    """
    return get_last_dos_boundary(patient_object_id)


@encounter.route("/attestations/<encounter_id>", methods=[microservice_constants.GET])
#@jwt_required
def get_attestations(encounter_id):
    """
    This API will retrieve encounter attestations
    :param encounter_id: this is encounter object id of a document
    in encounter collection
    :return: JSON
    """
    return get_encounter_attestations(encounter_id)


@encounter.route("/get/<patient_id>", methods=[microservice_constants.GET])
#@jwt_required
def get_encounters(patient_id):
    """
    API Call to get encounters of a patient
    """
    return get_patient_encounters(patient_id)

@encounter.route("/get-encounter-attestations/<patient_id>", methods=[microservice_constants.GET])
#@jwt_required
def get_combo(patient_id):
    """
    API Call to get encounters and the attestation of that encounter
    """
    return get_patient_encounters_attestation(patient_id)

@encounter.route("/update/<encounter_object_id>", methods=[microservice_constants.PUT])
def update_encounter_end_page(encounter_object_id):
    """
    This API will upsert the end page id to encounter collection's position list
    :param encounter_object_id: encounter collection object id
    :return: JSON
    """
    return update_encounter_end_position(request, encounter_object_id)


@encounter.route("/delete/<patient_object_id>/<dos_id>", methods=[
    microservice_constants.PATCH])
@jwt_required
def delete_encounter(patient_object_id, dos_id):
    """
    This API will Soft delete encounter_id entry from encounter collection.
    :return: JSON
    """

    return deletion_encounter(patient_object_id, dos_id)


# UPDTAE ATTESTATION
@encounter.route(
    "update-attestation/<encounter_id>", methods=[microservice_constants.PATCH]
)
@jwt_required
def update_attestation(encounter_id):
    """
    API Call to update attestation for specific encounterID
    """

    return update_attestation_view(request, encounter_id)


@encounter.route("dos/<encounter_object_id>", methods=[microservice_constants.PUT])
def add_dos(encounter_object_id):
    """
    This API will add dos to encounter collection
    :param encounter_object_id: encounter collection object id
    :return: JSON
    """
    return add_dos_encounters(request, encounter_object_id)


# VERIFY ENCOUNTERS ATTESTATION FOR PATIENT
@encounter.route("/verify-attestations/<patient_object_id>", methods=[microservice_constants.GET])
@jwt_required
def attestation_verification(patient_object_id):
    """
    This API will verify the attestation for particular patient in encounter collection
    :param patient_object_id:
    :return: JSON, status
    """
    return attestation_verification_view(patient_object_id)


@encounter.route("/show-pages/<encounter_id>", methods=[
    microservice_constants.GET])
@jwt_required
def nlp_data(encounter_id):
    """
    This API will get the NLP data for the given encounter
    :param encounter_id: encounter collection object id
    :return: object
    """
    return get_nlp_data(encounter_id)
