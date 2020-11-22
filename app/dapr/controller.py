from flask import request, Blueprint, Response, make_response
from v2.batch.schema import (
    APIAddBatchRequestSchema,
    APIUpdateBatchRequestSchema,
    APIAddBatchResponseSchema,
    APIUpdateBatchResponseSchema
)
from v2.batch.service import (
    create_batch,
    update_batch_by_batch_id
)
from v2.medical_record.schema import (
    APIAddMedicalRecordRequestSchema,
    APIUpdateMedicalRecordRequestSchema,
    APIAddMedicalRecordResponseSchema,
    APIUpdateMedicalRecordResponseSchema
)
from v2.medical_record.service import (
    create_medical_record,
    update_medical_record_by_id,
)
from v2.ocr.schema import (
    APIAddOCRPageRequestSchema,
    APIAddOCRPageResponseSchema
)
from v2.ocr.service import (
    create_ocr_page
)
from v2.encounter.schema import (
    APIAddEncounterRequestSchema,
    APIIsEncounterValidRequestSchema,
    ListOfEncounters,
    Encounter,
    APIUpdateEncounterResponseSchema,
    APIUpdateEncounterLabelRequestSchema,
    APIUpdateEncounterLabelResponseSchema
)
from v2.encounter.service import (
    create_encounter,
    get_encounters_by_medical_record_id,
    update_encounter_validation,
    get_encounter_by_id,
    update_encounter_labels
)
from v2.label.constants import LABELS
from v2.label.schema import LabelMetaData, ListOfLabelMetaData
from v2.label.service import get_all_labels_meta_data, get_label_meta_data

dapr = Blueprint("dapr", __name__)


@dapr.route("/save-spark-ocr-batch-output", methods=["POST"])
def save_batch_document() -> Response:
    """
    This method receives batch data from Spark OCR Microservice.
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
    print("Request to save batch data from Spark OCR Microservice")
    print(request.json, flush=True)
    request_schema = APIAddBatchRequestSchema()
    response_schema = APIAddBatchResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = create_batch(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 201)

@dapr.route("/update-batch-document/<batch_id>", methods=["PUT"])
def update_batch_document(batch_id: str) -> Response:
    """
    This method updates batch document.
    Accepts a list of Objects to update identified by batch_id.
    editable fields ['priority', 'medical_records']
    ---
    put:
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
                description: retrieved batch
                content:
                    application/json:
                        schema: APIUpdateBatchResponseSchema
    """
    print("Request to update batch document")
    print(request.json, flush=True)
    request_schema = APIUpdateBatchRequestSchema()
    response_schema = APIUpdateBatchResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = update_batch_by_batch_id(batch_id=batch_id, **validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)

@dapr.route("/save-spark-ocr-medical-record-output", methods=["POST"])
def save_spark_ocr_medical_record_output() -> Response:
    """
    Add Medical Record data to database from Spark OCR Microservice.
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
    print("Request to save Medical Record data from Spark OCR Microservice")
    print(request.json, flush=True)
    request_schema = APIAddMedicalRecordRequestSchema()
    response_schema = APIAddMedicalRecordResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = create_medical_record(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 201)

@dapr.route("/update-medical-record-document/<medical_record_id>", methods=["PUT"])
def update_medical_record_document(medical_record_id: str) -> Response:
    """
    Update Medical Record document using data from Spark OCR Microservice.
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
    print("Request to update Medical Record document")
    print(request.json, flush=True)
    request_schema = APIUpdateMedicalRecordRequestSchema()
    response_schema = APIUpdateMedicalRecordResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = update_medical_record_by_id(medical_record_id, **validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)

@dapr.route("/save-ocr-data", methods=["POST"])
def save_spark_ocr_data() -> Response:
    """
    Add OCR data to database from Spark OCR Microservice.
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

@dapr.route("/dapr-save-encounter-data", methods=["POST"])
def save_visit_recognition_output() -> Response:
    """
    This method receives Encounter data from Visit Recognition Microservice.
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
    print("Request to save Encounter data from Visit Recognition Microservice")
    print(request.json, flush=True)
    request_schema = APIAddEncounterRequestSchema()
    response_schema = Encounter()
    validated_request = request_schema.load(request.json)
    response_dict = create_encounter(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 201)


@dapr.route("/dapr-get-labels", methods=["POST"])
def get_labels() -> Response:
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

