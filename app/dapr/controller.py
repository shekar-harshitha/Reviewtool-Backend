from flask import request, Blueprint, Response, make_response
from v2.batch.schema import (
    APIAddBatchRequestSchema,
    APIAddBatchResponseSchema,
)
from v2.batch.service import (
    create_batch,
    get_all_batches,
    get_batch_by_id,
    update_batch_by_batch_id, get_medical_records,
)
from v2.medical_record.schema import (
    APIAddMedicalRecordRequestSchema,
    APIAddMedicalRecordResponseSchema
)
from v2.medical_record.service import (
    create_medical_record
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

dapr = Blueprint("dapr", __name__)


@dapr.route("/save-spark-ocr-batch-output", methods=["POST"])
def save_spark_ocr_output() -> Response:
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
    return make_response("INVOKE_RECEIVED", 200)
    # request_schema = APIAddBatchRequestSchema()
    # response_schema = APIAddBatchResponseSchema()
    # validated_request = request_schema.load(request.json)
    # response_dict = create_batch(**validated_request)
    # validated_response = response_schema.dump(response_dict)
    # return make_response(validated_response, 200)

@dapr.route("/save-spark-ocr-medical-record-output", methods=["POST"])
def save_spark_ocr_medical_record_output() -> Response:
    """
    This method receives Medical Record data from Spark OCR Microservice.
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
    return make_response("INVOKE_RECEIVED", 200)
    # request_schema = APIAddMedicalRecordRequestSchema()
    # response_schema = APIAddMedicalRecordResponseSchema()
    # validated_request = request_schema.load(request.json)
    # response_dict = create_medical_record(**validated_request)
    # validated_response = response_schema.dump(response_dict)
    # return make_response(validated_response, 200)

@dapr.route("/save-visit-recognition-output", methods=["POST"])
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
    return make_response("INVOKE_RECEIVED", 200)
    # request_schema = APIAddEncounterRequestSchema()
    # response_schema = Encounter()
    # validated_request = request_schema.load(request.json)
    # response_dict = create_encounter(**validated_request)
    # validated_response = response_schema.dump(response_dict)
    # return make_response(validated_response, 200)
