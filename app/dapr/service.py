import json
import os
import requests
from flask import make_response
from dapr.ext.grpc import App, InvokeServiceRequest, InvokeServiceResponse
from dapr.clients import DaprClient

def invoke_microservice_to_extract_icd_labels(binding_name: str, encounter: dict):
    """
    This method invokes Microservice to extract ICDs using binding
    :return: json
    """ 
    print("Invoke Microservice to extract ICDs")
    dapr_port = os.getenv("DAPR_HTTP_PORT", 3500)
    dapr_url = "http://localhost:{}/v1.0/bindings/{}".format(dapr_port, binding_name)
    payload = { "data": encounter, "operation": "create" }
    print(payload, flush=True)
    try:
        requests.post(dapr_url, json=payload)
        return make_response({"sucess":True}, 200)
    except Exception as e:
        print("Request to extract ICDs failed")
        return make_response({"sucess":False}, 500)

def invoke_nlp_microservice_to_update_icd_extraction_parameters(parameters: dict):
    """
    This method invokes NLP Microservice to update ICD extraction parameters
    :return: InvokeServiceResponse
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
        resp = dapr_client.invoke_service(
            'nlp-microservice',
            'update_icd_extraction_parameters',
            http_verb='PUT',
            http_querystring='',
            data=json.dumps(request_body, indent=4),
            content_type='application/json',            
        )
    return resp