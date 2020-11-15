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

dapr = Blueprint("dapr", __name__)


@dapr.route("/save-spark-ocr-output", methods=["POST"])
def save_spark_ocr_output() -> Response:
    """
    This method receives data from Spark OCR Microservice.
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
    print("Request to save data from Spark OCR Microservice")
    print(request.json, flush=True)
    request_schema = APIAddBatchRequestSchema()
    response_schema = APIAddBatchResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = create_batch(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)
