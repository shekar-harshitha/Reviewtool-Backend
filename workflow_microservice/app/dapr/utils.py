import json
import os
import requests
from flask import make_response
from dapr.clients import DaprClient
from manage import app
import app.dapr.constants as const


def invoke_microservice_to_extract_icd_labels(binding_name: str, encounter: dict):
    """
    This method invokes Microservice to extract ICDs using binding
    :return: json
    """ 
    print("Invoke Microservice to extract ICDs", flush=True)
    dapr_port = os.getenv("DAPR_HTTP_PORT", 3500)
    dapr_url = "http://localhost:{}/v1.0/bindings/{}".format(dapr_port, binding_name)
    payload = { "data": encounter, "operation": "create" }
    try:
        requests.post(dapr_url, json=payload)
        return make_response({"sucess":True}, 200)
    except Exception as e:
        print("Request to extract ICDs failed")
        return make_response({"sucess":False}, 500)

def invoke_nlp_microservice_to_update_icd_extraction_parameters(parameters: dict):
    """
    This method invokes NLP Microservice to update ICD extraction parameters
    :return: InvokeMethodResponse
    """
    print("Invoke NLP Microservice to update ICD extraction parameters")
    request_body = {
        "dataDir": "test suite/Test Sets/Set 8",
        "rulesDir": "resources/Rules/ICD10 Txt",
        "applyFilters": True,
        "categList": "[3]",
        "dateFix": True,
        "debug": True,
        "encoding": "UTF8",
        "fileMode": 0,
        "handleTags": False,
        "icdCateg": "HCC",
        "icdYear": 2017,
        "negation": 1,
        "processInputFiles": 1,
        "rulesMode": 0,
        "search": 1,
        "secRec": False,
        "stemming": True,
        "threshold": 0,
        "ocrTexts": []
    }
    with DaprClient() as dapr_client:
        resp = dapr_client.invoke_method(
            app_id='nlp-microservice',
            method_name='update_icd_extraction_parameters',
            http_verb='PUT',
            http_querystring='',
            data=json.dumps(request_body, indent=4),
            content_type='application/json',            
        )
    return resp


def invoke_ocr_microservice_to_reprocess_medical_record(medical_record: dict, ocr_failure_page_number=0):
    """
    This method invokes NLP Microservice to update ICD extraction parameters
    """
    print("Invoke OCR Microservice to reprocess Medical Record")
    request_body = {
        'page_number': ocr_failure_page_number,
        'batch_id': medical_record['batch_id'],
        'medical_record_id': medical_record['_id'],
        'medical_record_name': medical_record['medical_record_name'],
        'pdf_path': medical_record['s3_url'],
        'access_token': app.config[const.EASYOCR_API_KEY]
    }

    invoke_microservice_to_extract_icd_labels("ocr-reprocess-pdf", request_body)
