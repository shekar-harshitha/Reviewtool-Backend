import logging as log
import logging.handlers as handlers
import os
import sys
import unittest
import json
import requests
from functools import wraps
from datetime import datetime
from typing import Dict
from apispec import APISpec
from apispec.ext.marshmallow import MarshmallowPlugin
from apispec_webframeworks.flask import FlaskPlugin
from flask import request, Flask, jsonify, make_response, Response
from flask_api import status
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, verify_jwt_in_request, get_jwt_claims
import authentication.constants as auth_const
from flask_script import Manager
from flask_mail import Mail
import flask_excel
from flask_swagger_ui import get_swaggerui_blueprint

from dapr.ext.grpc import App, InvokeServiceRequest, InvokeServiceResponse
from dapr.clients import DaprClient

from pymongo import MongoClient
import redis
import constants as const
from config import Config


def create_app():
    flask_app = Flask(__name__)
    flask_app.config.from_object(Config)
    mongo_client = MongoClient(
        flask_app.config.get(const.MONGO_IP), flask_app.config.get(const.MONGO_PORT)
    )
    redis_connection = redis.Redis(
        host=flask_app.config.get(const.REDIS_HOST),
        port=flask_app.config.get(const.REDIS_PORT)
    )
    return flask_app, mongo_client, redis_connection


app, mongo, redis_client = create_app()

# Initialize Excel
flask_excel.init_excel(app)

# Initialize Database
microservice_db = mongo[app.config.get(const.MICROSERVICE_DB)]

# Initialize JWT Manager
app.config["JWT_SECRET_KEY"] = const.SECRET_KEY
jwt = JWTManager(app)

# Initialize Flask Bcrypt
bcrypt = Bcrypt(app)

# Initialize Flask Manager
manager = Manager(app)

# Initialize Flask Mail
mail = Mail(app)
app.app_context().push()
current_date = datetime.now().strftime("%m_%d_%Y")
file_handler = handlers.RotatingFileHandler(f"{const.LOG_FILENAME}_{current_date}.log")
file_handler.setFormatter(log.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
stdout_handler = log.StreamHandler(stream=sys.stdout)
stdout_handler.setFormatter(log.Formatter("%(asctime)s - %(levelname)s - %(message)s"))

app.logger.handlers = [file_handler, stdout_handler]
app.logger.setLevel(app.config.get(const.LOG_LEVEL))

# Initialize/Check redis connection
try:
    redis_client.ping()
except:
    redis_client = None

# Create an APISpec
spec = APISpec(
    title="workflow microservice",
    version="1.0.0",
    openapi_version="3.0.2",
    plugins=[FlaskPlugin(), MarshmallowPlugin()],
)

# security scheme support
basic_auth = {"type": "http", "scheme": "basic"}
spec.components.security_scheme("basicAuth", basic_auth)
bearer_auth = {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
spec.components.security_scheme("bearerAuth", bearer_auth)

# Initialize Swagger
SWAGGER_URL = "/swagger"  # URL for exposing Swagger UI (without trailing '/')
API_URL = "/open-api"  # Our API url

# Call factory function to create our blueprint
swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,  # Swagger UI static files will be mapped to '{SWAGGER_URL}/dist/'
    API_URL,
    config={  # Swagger UI config overrides
        "app_name": "workflow microservice"
    }
)


def init_apispec(_app: Flask) -> None:
    with _app.test_request_context():
        for rule in _app.url_map.iter_rules():
            spec.path(view=_app.view_functions[rule.endpoint])


@jwt.invalid_token_loader
def my_invalid_token_callback(invalid_token) -> (str, int):
    """
    :param invalid_token:

    This functions overrides the default
    behavior of JWT and returns user friendly response against
    an invalid token.

    :return json_response, status:
    """
    app.logger.error(
        f"Workflow - Authentication - Invalid Token provided by user."
        f" Please check your token and try again."
    )
    return jsonify(const.INVALID_TOKEN), status.HTTP_401_UNAUTHORIZED


@jwt.expired_token_loader
def expired_token_callback(expired_token: Dict[str, str]) -> (str, int):
    """
       :param expired_token:

       This functions overrides the default
       behavior of JWT and returns user friendly response against
       an expired token.

       :return json_response, status:
    """
    app.logger.error(
        f"Workflow - Authentication - Token has expired for user "
        f"with id {expired_token['identity']}. "
        f"Please re login and get a new token..."
    )
    return jsonify(const.TOKEN_EXPIRED), status.HTTP_401_UNAUTHORIZED


# jwt admin decorator
def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        claims = get_jwt_claims()
        if claims[auth_const.USER_TYPE] != auth_const.ADMIN:
            return jsonify(const.REQUIRE_ADMIN), status.HTTP_403_FORBIDDEN
        else:
            return fn(*args, **kwargs)

    return wrapper


@manager.command
def run():
    """
    Main Function that starts the Flask App.
    """
    # init_apispec(app)
    app.run(
        debug=app.config.get(const.DEBUG),
        host=app.config.get(const.HOST_IP),
        port=app.config.get(const.HOST_PORT),
    )


@manager.command
def test():
    """
    Runs all test Cases with this manager command
    """
    base_path = os.getcwd()
    suite = unittest.TestSuite()
    print("#" * 40)
    for directory in os.listdir(base_path):
        if os.path.isdir(directory):
            try:
                suite.addTests(
                    unittest.TestLoader().discover(
                        f"{base_path}/{directory}/tests", pattern="test*.py"
                    )
                )
                print(f"Found test cases in {directory} directory")
            except:
                print(f"No tests in {directory} directory")
            finally:
                print("#" * 40)
    print("Executing all test cases now...")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful():
        print(f"Successfully executed all tests in all directories")
        return 0
    return 1

def invoke_nlp_microservice_process_text(req_text: str):
    """
    This method invokes NLP Microservice to extract ICDs
    :return: InvokeServiceResponse
    """ 
    print("Invoke NLP Microservice to extract ICDs")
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
        "ocrText": req_text
    }
    with DaprClient() as dapr_client:
        resp = dapr_client.invoke_service(
            'nlp-microservice',
            'icd_extraction',
            http_verb='PUT',
            http_querystring='',
            data=json.dumps(request_body, indent=4),
            content_type='application/json',            
        )
        print(resp, flush=True)
    return resp

def test_nlp_microservice_invocation():
    print("Invoke NLP Microservice to extract ICDs")
    text = 'WALEED F. NEMER, M.D\\n908 E. WATERLOO RD\\nSUITE 1A\\nAKRON, OH 44306\\nPhone 3307734500 Fax 3307734515\\n\\nROSE A BAKER (11/9/1935)                                        Jul 31, 2018 Tue 09:23 AM\\n\\n# OSTEOARTHROSIS UNSPECIFIED WHETHER GENERALIZED OR LOCALIZED (000):\\n# CALCANEAL SPUR (M77.30):\\n#NO CURRENT ACTIVE DIAGNOSES\\n\\n# Radiculopathy (G54.9):\\n\\n# Back pain (M54.9):\\n\\n# Ankle edema (R60.0):\\n\\n# Lumbar radiculopathy (M54.16):\\n\\n# Lumbosacral radiculopathy (M54.17):\\n\\n. PLAN:RECENT MEDICAL ISSUES WITH MANAGEMENT:\\n\\nXXXXXKXKXKKKKXKKKKKKXKKKKK KKK KKK\\n\\nRE:POST NASAL DRIP:RECOMMEND BENEDRYL 25MG /QHS\\n\\nFlonase inhaler one puff in each nostril b.i.d.\\n\\nRE:INSOMNIA\\"\\n\\nDiscussed with the patient all the possible causes of insomnia and sleep disorders. Recommended\\nabstaining from all caffiene products and alcohol. Provided educational materials related to the diagnosis and\\ntreatment of insomnia and sleep disorders.\\n\\nIn light of uncontrolled hypertension, IMPROVED CONTINUE\\nSTRICT LOW SALT DIET AND WT REDUCTION\\n\\nPORTABLE ARTERIAL DOPPLER WAS PERFORMED WITH GOOD PERIPHERAL PULSES\\n\\nS/P TRIGGER POINT INJECTIONSX2\\n\\nDiscussed low salt diet, weight, and exersice. Stressed life style modifications. Discussed all the possible\\ncomplications of hypertension, including and not restricted to CAD, hypertensive nephropathy, and CVA.\\nProvided educational material related to the diagnosis and treatment of hypertension.\\n\\nCQI: Hypertension Quality measures:\\n\\nPatient had BP recorded at each visit.\\n\\nPatient had BP <140/90.\\n\\nWhenever SBP > 140 or DBP > 90, a plan of care was documented.\\n\\nRE:ARTHRITIC JOINTS,CELEBREX 200MG /DAY\\n\\nC/O OCCASIONAL LT KNEE PAIN//INITIATED CONSERVATIVE TREATMENT&HEAT THERAPY WITH\\nJOINT EXERCISES//\\n\\n \\n\\nRE: BACK PAIN :: , IMPROVED /CELEBREX 200 mg with food daily.      educated for back exercises and\\nHeat therapy //RECOMMEND BACK BRACE/ REV: XRAYS L/S SPINE,CONSISTENT WITH DJD /\\n\\nLOST 3POUNDS AGAIN ,BMI greater than 30.Discussed with the patient means for weight\\nreduction,/EDUCATED REGARDING CALORIE COUNT /INSTRUCTED TO DECREASE CALORIE INTAKE\\nBY 400 CALORIE /DAY XXXALSO COMPLEMENTED WITH EXERCISING THREE TIMES /WEEK ,ONE'
    icd_extraction_result = invoke_nlp_microservice_process_text(text)
    print("ICD Extraction result")
    print(icd_extraction_result, flush=True)

@app.route("/redis-test", methods=[const.GET])
def redis_test():
    try:
        redis_client.publish('test', 'hello from workflow')
        return make_response('publish success', status.HTTP_200_OK)
    except:
        return make_response('no redis connected', status.HTTP_400_BAD_REQUEST)


@app.route("/healthz", methods=[const.GET])
def healthz():
    """
    This method retrun http 200
    :return: json, success
    """
    return json.dumps({'success': True}), 200, {'ContentType': 'application/json'}


@app.route("/open-api", methods=[const.GET])
def open_api():
    """
    This method returns Open api 3 swagger documentation.
    :return: json, success
    """
    return json.dumps(spec.to_dict(), indent=2), 200, {'ContentType': 'application/json'}

@app.route("/invoke-nlp-microservice", methods=[const.POST])
def invoke_nlp_microservice():
    """
    This method invokes NLP microservice using output binding.
    :return: json
    """
    print("Request to invoke NLP Microservice using output binding")
    dapr_port = os.getenv("DAPR_HTTP_PORT", 3500)
    dapr_url = "http://localhost:{}/v1.0/bindings/nlp-binding".format(dapr_port)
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
        "ocrTexts": request.json.text
    }
    payload = { "data": request_body, "operation": "create" }
    try:
        response = requests.post(dapr_url, json=payload)
        print("ICD Extraction result")
        print(response, flush=True)
        return make_response({"sucess":True}, 200)
    except Exception as e:
        print(e, flush=True)
        return make_response({"sucess":False}, 500)

@app.route("/save-visit-recognition-output-test", methods=[const.POST])
def save_visit_recognition_output_test():
    """
    This method receives data from VR Microservice.
    :return: str
    """
    print("Request to save data from VR Microservice")
    print(request.json, flush=True)
    # test_nlp_microservice_invocation()
    # icd_extraction_result = invoke_nlp_microservice_process_text(str(request.get_data(), 'utf-8'))
    # print("ICD Extraction")
    # print(icd_extraction_result, flush=True)
    return make_response("INVOKE_RECEIVED", 200)

@app.route("/save-icd-extraction-output", methods=[const.PUT])
def save_icd_extraction_output():
    """
    This method receives data from NLP Microservice.
    :return: str
    """
    print("Request to save data from NLP Microservice")
    print(request.json, flush=True)
    return make_response(request.json, 200)

@app.route("/save-icd-extraction-text", methods=[const.PUT])
def save_icd_extraction_text():
    """
    This method receives data from NLP Microservice.
    :return: str
    """
    print("Request to save data from NLP Microservice ")
    print(request.get_data(), flush=True)
    return make_response(request.json, 200)

@app.errorhandler(status.HTTP_404_NOT_FOUND)
def not_found(e):
    return make_response(const.LINK_NOT_FOUND, status.HTTP_404_NOT_FOUND)


@app.after_request
def add_cors_headers(response: Response) -> Response:
    """
    Adds [Access-Control-Allow-Origin: *, Access-Control-Allow-Headers: 'Content-Type,Authorization,
    and Access-Control-Allow-Methods: * to all responses.
    Args:
        response: Response

    Returns:
        Response
    """
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', '*')
    return response


if __name__ == "__main__":
    """
    Register all the Apps Routes and Run Flask Manager 
    against provided parameters.
    """
    from authentication import controller as authentication_contoller
    from login_configurations import controller as login_configuration_controller
    from configurations import controller as configuration_controller
    from global_metadata import controller as global_metadata_controller
    from patient import controller as patient_controller
    from local_metadata import controller as local_metadata_controller
    from save_page import controller as save_page_controller
    from workflow_mangement_view import controller as workflow_mangement_view_controller
    from ocr import controller as ocr_controller
    from encounter import controller as encounter_controller
    from customer import controller as customer_controller
    from workflow import controller as workflow_controller
    from encounter import controller as encounter_controller
    from icd import controller as icd_controller
    from nlp import controller as nlp_controller
    from batches import controller as batches_controller
    from mapping import controller as mapping_controller
    from v2.medical_record import controller as v2_medical_record_controller
    from v2.attestation import controller as v2_attestation_controller
    from v2.encounter import controller as v2_encounter_controller
    from v2.label import controller as v2_label_controller
    from v2.batch import controller as v2_batch_controller
    from v2.ocr import controller as v2_ocr_controller
    from v2.medical_record_status import controller as v2_medical_record_status_controller
    from v2.errors import errors
    from dapr import controller as dapr_controller

    # Initialize Exception handling
    app.register_blueprint(errors.errors)

    # Initialize Routes
    app.register_blueprint(
        v2_batch_controller.batches, url_prefix="/v2/batch"
    )
    app.register_blueprint(
        v2_label_controller.label, url_prefix="/v2/label"
    )
    app.register_blueprint(
        v2_encounter_controller.encounter, url_prefix="/v2/encounter"
    )
    app.register_blueprint(
        v2_medical_record_controller.medical_record, url_prefix="/v2/medical-record"
    )
    app.register_blueprint(
        v2_medical_record_status_controller.medical_record_status,
        url_prefix="/v2/medical-record-status"
    )
    app.register_blueprint(
        v2_attestation_controller.attestation, url_prefix="/v2/attestation"
    )
    app.register_blueprint(
        v2_ocr_controller.ocr, url_prefix="/v2/ocr"
    )
    app.register_blueprint(
        customer_controller.customer, url_prefix="/customer"
    )
    app.register_blueprint(
        workflow_controller.workflow, url_prefix="/workflow"
    )
    app.register_blueprint(
        authentication_contoller.auth, url_prefix="/auth"
    )
    app.register_blueprint(
        login_configuration_controller.login_config, url_prefix="/user-config"
    )
    app.register_blueprint(
        configuration_controller.config, url_prefix="/config"
    )
    app.register_blueprint(
        global_metadata_controller.global_metadata, url_prefix="/global-metadata"
    )
    app.register_blueprint(
        patient_controller.patient, url_prefix="/patient"
    )
    app.register_blueprint(
        local_metadata_controller.local_metadata, url_prefix="/local-metadata"
    )
    app.register_blueprint(
        save_page_controller.save_page, url_prefix="/save"
    )
    app.register_blueprint(
        workflow_mangement_view_controller.update_workflow, url_prefix="/patient-status"
    )
    app.register_blueprint(
        ocr_controller.ocr, url_prefix="/ocr"
    )
    app.register_blueprint(
        encounter_controller.encounter, url_prefix="/encounter"
    )
    app.register_blueprint(
        icd_controller.icd, url_prefix="/icd"
    )
    app.register_blueprint(
        nlp_controller.nlp, url_prefix="/nlp"
    )
    app.register_blueprint(
        batches_controller.batches, url_prefix="/batches"
    )
    app.register_blueprint(
        mapping_controller.mapping, url_prefix="/mapping"
    )
    app.register_blueprint(
        dapr_controller.dapr
    )
    app.register_blueprint(
        swaggerui_blueprint, url_prefix=SWAGGER_URL
    )
    with app.test_request_context():
        spec.path(view=authentication_contoller.login)
        spec.path(view=authentication_contoller.forgot_password)
        spec.path(view=authentication_contoller.reset_password)
        spec.path(view=authentication_contoller.change_password)
        spec.path(view=authentication_contoller.get_users)
        spec.path(view=authentication_contoller.get_user)
        spec.path(view=authentication_contoller.add_user)
        spec.path(view=authentication_contoller.update_user)
        spec.path(view=authentication_contoller.remove_user)
        spec.path(view=v2_batch_controller.add_batch)
        spec.path(view=v2_batch_controller.get_batches)
        spec.path(view=v2_batch_controller.get_batch)
        spec.path(view=v2_batch_controller.get_batches_medical_records)
        spec.path(view=v2_batch_controller.update_batch)
        spec.path(view=v2_medical_record_controller.add_medical_record)
        spec.path(view=v2_medical_record_controller.get_medical_record_by_id_request)
        spec.path(view=v2_medical_record_controller.update_medical_record)
        spec.path(view=v2_ocr_controller.add_ocr_page)
        spec.path(view=v2_ocr_controller.get_ocr_page_by_id_request)
        spec.path(view=v2_ocr_controller.get_ocr_page_by_encounter_id_request)
        spec.path(view=v2_ocr_controller.get_ocr_page_by_medical_record_id_request)
        spec.path(view=v2_encounter_controller.add_encounter)
        spec.path(view=v2_encounter_controller.get_encounter_by_id_request)
        spec.path(view=v2_encounter_controller.get_encounters_by_medical_record)
        spec.path(view=v2_encounter_controller.is_encounter_valid)
        spec.path(view=v2_encounter_controller.add_labels_to_encounter)
        spec.path(view=v2_encounter_controller.get_ocr_pages_by_encounter)
        spec.path(view=v2_label_controller.get_all_label_meta_data)
        spec.path(view=v2_label_controller.get_label_meta_data_request)
        spec.path(view=v2_attestation_controller.post_attestation)
        spec.path(view=v2_attestation_controller.get_attestation_by_id_request)
        spec.path(view=v2_attestation_controller.post_escalation_attestation)
        spec.path(view=v2_attestation_controller.get_attestation_by_entity_id_request)
        spec.path(view=v2_medical_record_status_controller.update_medical_record_status_request)

    manager.run()
