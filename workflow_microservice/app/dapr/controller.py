from flask import request, Blueprint, Response, make_response
from flask_api import status
from marshmallow import ValidationError

from app.controller import controller_wrapper
from logger import BaseLogger
import threading
from app.dapr.schema import BatchTrainingDataRequestSchema
from app.dapr.utils import dapr_api_token_required, invoke_microservice_method_using_binding
from app.batch.schema import (
    APIAddBatchRequestSchema,
    APIUpdateBatchRequestSchema,
    APIAddBatchResponseSchema,
    APIUpdateBatchResponseSchema
)
from app.batch.service import (
    create_batch,
    update_batch_by_batch_id,
    upload_batch_training_data
)
from app.batch_status.schema import (
    APIUpdateBatchStatusRequestSchema,
    APIUpdateBatchStatusResponseSchema,
    APIGetBatchStatusResponseSchema,
)
from app.batch_status.service import (
    add_or_update_batch_status, get_batch_status_by_batch_id
)
from app.label_position.service import get_labels_positions_boundary
from app.medical_record.schema import (
    APIAddMedicalRecordRequestSchema,
    APIUpdateMedicalRecordRequestSchema,
    APIAddMedicalRecordResponseSchema,
    APIUpdateMedicalRecordResponseSchema,
)
from app.medical_record.service import (
    create_medical_record,
    update_medical_record_by_id,
    start_icd_extraction
)
from app.ocr.schema import (
    APIAddOCRPageRequestSchema,
    APIAddOCRPageResponseSchema,
    APIGetOCRPagesResponse
)
from app.ocr.service import (
    create_ocr_page,
    get_ocr_pages_for_encounter_id
)
from app.encounter.schema import (
    APIAddEncounterRequestSchema,
    Encounter,
    Position,
    APIUpdateEncounterLabelRequestSchema,
    APIUpdateEncounterLabelResponseSchema
)
from app.encounter.service import (
    create_encounter,
    update_encounter_labels,
    get_encounters_by_medical_record_id
)
from app.medical_record_status.schema import APIUpdateMedicalRecordStatusRequestSchema, \
    APIUpdateMedicalRecordStatusResponseSchema
from app.medical_record_status.service import (
    update_medical_record_status_by_id
)

from app.batch_status.constants import BATCH_STATUS
from app.label.constants import LABELS
from app.ocr.constants import PAGES
from app.label.schema import ListOfLabelMetaData
from app.label.service import get_all_labels_meta_data

from app.icd_model_mapping.schema import ICDLabelRequest, ICDSingleLabelResponse
from app.icd_model_mapping.service import get_icd_label_meta_data
from app.workflow.views import get_workflow_id
from manage import admin_required

logger = BaseLogger('Dapr Controller')

dapr = Blueprint("dapr", __name__)


@dapr.route("/dapr-save-batch", methods=["POST"])
@dapr_api_token_required
@controller_wrapper(
    logger=logger,
    msg='Dapr request to create Batch',
    details=['year', 'plan', 'provider', 'customer', 'priority', 'type']
)
def dapr_save_batch_document() -> Response:
    """
    This method receives batch data from OCR Microservice to create Batch document.
    ---
    post:
        description: Create a Batch. optionally provide a list of Medical Record id to link.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APIAddBatchRequestSchema
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIAddBatchResponseSchema
    """
    print("Dapr request to create Batch", flush=True)
    request_schema = APIAddBatchRequestSchema()
    response_schema = APIAddBatchResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = create_batch(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 201)


@dapr.route("/dapr-update-batch/<batch_id>", methods=["PUT"])
@dapr_api_token_required
@controller_wrapper(logger=logger, msg='Dapr request to update batch by ID', details=['batch_id', 'priority'])
def dapr_update_batch_by_batchid(batch_id: str) -> Response:
    """
    Update batch by batch id.
    Accepts a list of Objects to update identified by batch_id.
    editable fields ['priority', 'medical_records', 'metadata']
    Only Accessible from Admin type user.
    ---
    put:
        description: Update Batch by Batch ID.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateBatchRequestSchema
        responses:
            "200":
                description: update batch
                content:
                    application/json:
                        schema: APIUpdateBatchResponseSchema
    """
    request_schema = APIUpdateBatchRequestSchema()
    response_schema = APIUpdateBatchResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = update_batch_by_batch_id(batch_id=batch_id, **validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@dapr.route("/dapr-update-batch-status", methods=["PUT"])
@dapr_api_token_required
@controller_wrapper(logger=logger, msg='Dapr request to update batch status', details=['workflow_id', 'entity_id'])
def dapr_update_batch_status() -> Response:
    """
    Create or Update Batch Status for an Batch
    ---
    put:
        description: Update Status for an Batch.
        requestBody:
            content:
                application/json:
                    schema: APIUpdateBatchStatusRequestSchema
        responses:
            "200":
                description: attestation id
                content:
                    application/json:
                        schema: APIUpdateBatchStatusResponseSchema
    """
    print("Dapr request to update batch status", flush=True)
    print(request.json, flush=True)
    request_schema = APIUpdateBatchStatusRequestSchema()
    response_schema = APIUpdateBatchStatusResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = add_or_update_batch_status(
        **validated_request
    )
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@dapr.route("/dapr-get-batch-status/<batch_id>", methods=["GET"])
@dapr_api_token_required
@controller_wrapper(logger=logger, msg='Dapr request to get batch status', details=['batch_id'])
def dapr_get_batch_status(batch_id: str) -> Response:
    """
    Get BatchStatus objet by Batch id
    ---
    get:
        description: Get BatchStatus objet by Batch id
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Batch Status Object
                content:
                    application/json:
                        schema: APIGetBatchStatusResponseSchema
    """
    response_schema = APIGetBatchStatusResponseSchema()
    response_dict = get_batch_status_by_batch_id(
        batch_id,
        return_raw=True
    )
    envelope = {BATCH_STATUS: response_dict}
    validated_response = response_schema.dump(envelope)
    return make_response(validated_response, 200)


@dapr.route("/dapr-save-medical-record", methods=["POST"])
@dapr_api_token_required
@controller_wrapper(
    logger=logger,
    msg='Dapr request to save Medical Record',
    details=['file_name', 'batch_id', 'total_pages', 's3_url']
)
def dapr_save_medical_record() -> Response:
    """
    Add Medical Record data to database from OCR Microservice.
    ---
    post:
        description: Add a MedicalRecord object to the database and link to Batch.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APIAddMedicalRecordRequestSchema
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIAddMedicalRecordResponseSchema
    """
    request_schema = APIAddMedicalRecordRequestSchema()
    response_schema = APIAddMedicalRecordResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = create_medical_record(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 201)


@dapr.route("/dapr-update-medical-record/<medical_record_id>", methods=["PUT"])
@dapr_api_token_required
@controller_wrapper(logger=logger, msg='Dapr request to update Medical Record by ID', details=['medical_record_id'])
def dapr_update_medical_record(medical_record_id: str) -> Response:
    """
    Update MedicalRecord by MedicalRecord id.
    ---
    put:
        description: Update MedicalRecord by Id.
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateMedicalRecordRequestSchema
        responses:
            "200":
                description: updated MedicalRecord
                content:
                    application/json:
                        schema: APIUpdateMedicalRecordResponseSchema
    """
    request_schema = APIUpdateMedicalRecordRequestSchema()
    response_schema = APIUpdateMedicalRecordResponseSchema()
    # made a breaking change on the Medical Record Collection
    request_raw = {
        **request.json,
        "comment": None,
    }
    validated_request = request_schema.load(request_raw)
    response_dict = update_medical_record_by_id(medical_record_id, **validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@dapr.route("/dapr-create-ocr-page", methods=["POST"])
@dapr_api_token_required
@controller_wrapper(logger=logger, msg='Dapr request to create OCR page', details=['medical_record_id', 'page_number'])
def dapr_create_ocr_page() -> Response:
    """
    Add OCR data to database from OCR Microservice.
    ---
    post:
        description: Create an OCR page and add to the id to a Medical Record.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APIAddOCRPageRequestSchema
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIAddOCRPageResponseSchema
    """
    request_schema = APIAddOCRPageRequestSchema()
    response_schema = APIAddOCRPageResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = create_ocr_page(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 201)


@dapr.route("/dapr-create-encounter", methods=["POST"])
@dapr_api_token_required
@controller_wrapper(
    logger=logger,
    msg='Dapr request to create Encounter',
    details=['medical_record_id', 'confidence_score']
)
def dapr_create_encounter() -> Response:
    """
    This method creates an Encounter with data from Visit Recognition Microservice.
    ---
    post:
        description: Create an encounter. Requires the MedicalRecord id and Encounter start/end page
            ids.
            You have an option of providing a list of Labels for visit recognition.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APIAddEncounterRequestSchema
        responses:
            "200":
                description: created encounter data
                content:
                    application/json:
                        schema: Encounter
    """
    encounter = request.json
    # check if to perform icd extraction
    perform_icd_extraction = encounter.pop("performIcdExtraction", False)
    # check if last encounter
    last_encounter = encounter.pop("last", False)
    # create encounter
    request_schema = APIAddEncounterRequestSchema()
    response_schema = Encounter()
    validated_request = request_schema.load(encounter)
    response_dict = create_encounter(
        medical_record_id=validated_request.get('medical_record_id'),
        confidence_score=validated_request.get('confidence_score'),
        label_positions=validated_request.get('vr_recognition_labels')
    )
    validated_response = response_schema.dump(response_dict)
    if perform_icd_extraction:
        if last_encounter:
            validated_response['last'] = True
        invoke_microservice_method_using_binding("nlp-icd-extraction", validated_response)
        # invoke_microservice_method_using_binding("ner-icd-extraction", validated_response)
    return make_response(validated_response, 201)


@dapr.route("/dapr-invoke-icd-extraction/<medical_record_id>", methods=["PUT"])
@dapr_api_token_required
@controller_wrapper(logger=logger, msg='Dapr request to invoke icd extraction for MR', details=['medical_record_id'])
def dapr_invoke_icd_extraction(medical_record_id: str) -> Response:
    """
    This method invokes icd extraction for a medical record.
    ---
    put:
        description: Invoke ICD Extraction. Requires the MedicalRecord id
        parameters:
            - name: medical_record_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: status of icd extraction invocation
                content:
                    application/json
    """
    # get encounters for mr
    encounters = get_encounters_by_medical_record_id(medical_record_id, filter_non_valid=True)

    # perform icd extraction
    request_queued_successfully = start_icd_extraction(medical_record_id, encounters)

    if request_queued_successfully:
        return make_response({"success": request_queued_successfully}, 200)
    else:
        return make_response({"success": request_queued_successfully}, 500)


@dapr.route("/dapr-get-labels", methods=["GET"])
@dapr_api_token_required
@controller_wrapper(logger=logger, msg='Dapr request to get all labels')
def dapr_get_labels() -> Response:
    """
    This method gets all label name and description..
    ---
    post:
        description: Get label name and description.
        parameters: []
        requestBody: {}
        responses:
            "200":
                description: created encounter data
                content:
                    application/json:
                        schema: ListOfLabelMetaData
    """
    response_schema = ListOfLabelMetaData()
    raw_labels = get_all_labels_meta_data()
    response_envelope = {LABELS: raw_labels}
    validated_request = response_schema.dump(response_envelope)
    return make_response(validated_request, 200)


@dapr.route("/dapr-get-ocr-pages-by-encounter-id/<encounter_id>", methods=["GET"])
@dapr_api_token_required
@controller_wrapper(logger=logger, msg='Dapr request to get OCR Pages by encounter ID', details=['encounter_id'])
def dapr_get_ocr_page_by_encounter_id_request(encounter_id: str) -> Response:
    """
    Get OCR Pages by an Encounter ID.
    ---
    get:
        description: Get a List of OCRPages by Encounter Id
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIAddOCRPageResponseSchema
    """
    response_schema = APIGetOCRPagesResponse()
    response_dict = get_ocr_pages_for_encounter_id(encounter_id)
    response_envelope = {PAGES: response_dict}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@dapr.route("/dapr-get-icd-label", methods=["POST"])
@dapr_api_token_required
@controller_wrapper(
    logger=logger,
    msg='Dapr request to get ICD Label Metadata',
    details=['plans', 'year', '_id', 'icd_code', 'description']
)
def get_icd_label_meta_data_request() -> Response:
    """
    TODO: this should be updated to a post and the request body should be query params

    Get ICD label by year and id, icd_code or description.
    ---
    post:
        description: Get ICD label by year and id, icd_code or description..
        requestBody:
            content:
                application/json:
                    schema: ICDLabelRequest
        responses:
            "200":
                description: created encounter data
                content:
                    application/json:
                        schema: ICDSingleLabelResponse
    """
    request_schema = ICDLabelRequest()
    response_schema = ICDSingleLabelResponse()
    validated_request = request_schema.load(request.json)
    label_meta_data = get_icd_label_meta_data(**validated_request)
    validated_response = response_schema.dump(label_meta_data)
    return make_response(validated_response, 200)


@dapr.route("/dapr-save-icd-labels/<encounter_id>", methods=["PUT"])
@dapr_api_token_required
@controller_wrapper(
    logger=logger,
    msg='Dapr request to Add ICD Labels to Encounter',
    details=['encounter_id', 'service']
)
def add_icd_labels_to_encounter(encounter_id) -> Response:
    """
    Update Encounter with ICD Labels
    ---
    put:
        description: Update encounter with ICD labels.
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateEncounterLabelRequestSchema
        responses:
            "200":
                description: Encounter was updated.
                content:
                    application/json:
                        schema: APIUpdateEncounterLabelResponseSchema
    """
    request_schema = APIUpdateEncounterLabelRequestSchema()
    response_schema = APIUpdateEncounterLabelResponseSchema()
    validated_request = request_schema.load(request.json)
    updated_encounter_id = update_encounter_labels(
        encounter_id,
        **validated_request
    )
    validated_response = response_schema.dump(updated_encounter_id)
    return make_response(validated_response, 200)


@dapr.route("/dapr-update-medical-record-status/<workflow_status_id>", methods=["PUT"])
@dapr_api_token_required
@controller_wrapper(
    logger=logger,
    msg='Dapr request to update medical record status',
    details=['workflow_status_id', 'entity_id']
)
def dapr_update_medical_record_status(workflow_status_id) -> Response:
    """
    Update Status for Medical Record
    ---
    put:
        description: Update Status for a Medical Record.
        parameters:
            - name: workflow_status_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateMedicalRecordStatusRequestSchema
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIUpdateMedicalRecordStatusResponseSchema
    """
    request_schema = APIUpdateMedicalRecordStatusRequestSchema()
    response_schema = APIUpdateMedicalRecordStatusResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = update_medical_record_status_by_id(
        work_flow_id=workflow_status_id,
        **validated_request
    )
    # update workflow state id or assignee id
    update_medical_record_by_id(
        medical_record_id=request.json['entityId'],
        state_id=workflow_status_id,
    )

    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@dapr.route("/dapr-get-workflow-id/<label>", methods=["GET"])
@dapr_api_token_required
@controller_wrapper(logger=logger, msg='Dapr request to get workflow id for label')
def dapr_get_workflow_id_for_label(label):
    """
    Get workflow id by label.
    ---
    get:
        description: Get workflow id by label
        requestBody:{}
        responses:
            "200":
                description: workflow id
                content:
                    application/json:  
                        {
                            "workflow_object_id": ""
                        }
    """
    return get_workflow_id(label)


@dapr.route("/dapr-get-encounter-boundaries/<encounter_id>", methods=["GET"])
@dapr_api_token_required
@controller_wrapper(
    logger=logger,
    msg='Dapr request to get encounter boundaries by encounter id',
    details=['encounter_id']
)
def dapr_get_encounter_boundaries_by_id_request(encounter_id: str):
    """
    Get encounter boundaries by encounter_id
    ---
    get:
        description: Get encounter boundaries by encounter_id
        parameters:
            - name: encounter_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: Encounter boundaries were found.
                content:
                    application/json:
                        schema: Encounter
        security:
            - bearerAuth: []
    """
    response_schema = Position()
    position = get_labels_positions_boundary(encounter_id, map_to_labels=True)
    validated_request = response_schema.dump(position)
    return make_response(validated_request, 200)


@dapr.route("/dapr-get-batch-training-data", methods=["GET"])
@admin_required
@controller_wrapper(logger=logger, msg='Dapr request to upload batch training data', details=['batch_id', 'batch_name'])
def dapr_upload_batch_training_data():
    """
    Upload batch training data by batch name or id
    ---
    get:
        description: Upload batch training data by batch name or id
        parameters:
            - name: batch_id
              in: query
            - name: batch_name
              in: query
        requestBody: {}
        responses:
            "200":
                description: batch training data
                content:
                    application/json:
                        schema: dict
        security:
            - bearerAuth: []
    """
    request_schema = BatchTrainingDataRequestSchema()
    validated_request = request_schema.load(request.values)
    upload_batch_data_thread = threading.Thread(
        target=upload_batch_training_data,
        name=f'upload_training_data',
        kwargs=validated_request
    )
    upload_batch_data_thread.start()
    return make_response({'batch_training_data_upload': 'STARTED'}, status.HTTP_200_OK)
