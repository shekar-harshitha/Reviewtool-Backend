import logging as log
import logging.handlers as handlers
import os
import sys
import unittest
import json
from functools import wraps
from datetime import datetime
from typing import Dict
from apispec import APISpec
from apispec.ext.marshmallow import MarshmallowPlugin
from apispec_webframeworks.flask import FlaskPlugin
from flask import Flask, jsonify, make_response, Response
from flask_api import status
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, verify_jwt_in_request, get_jwt_claims
import authentication.constants as auth_const
from flask_script import Manager
from flask_mail import Mail
import flask_excel
from flask_swagger_ui import get_swaggerui_blueprint
import HtmlTestRunner
from pymongo import MongoClient
import redis
import constants as const
import tests.constants as test_const
from config import Config
import coverage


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
app.config["JWT_SECRET_KEY"] = app.config.get(const.SECRET_KEY)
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

# Initialize Flask Logging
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
def unittests(
        test_module='',
        file_pattern=test_const.UNIT_TEST_FILE_PATTERN,
        stop_on_fail=False,
        verbosity=2,
        generate_report=False,
        cover=False,
        html_coverage_report=False,
        xml_coverage_report=False):
    """
    Runs all unit test Cases with this manager command
    """
    # convert string command line args if needed
    if type(verbosity) == str:
        verbosity = int(verbosity)
    print(f"Running Unit Tests with Args:\n"
          f"\ttest_module = {test_module}\n"
          f"\tfile_pattern = {file_pattern}\n"
          f"\tstop_on_fail = {stop_on_fail}\n"
          f"\tverbosity = {verbosity}\n"
          f"\tgenerate_report = {generate_report}\n"
          f"\tcoverage = {cover}\n"
          f"\thtml_coverage_report = {html_coverage_report}\n"
          f"\txml_coverage_report = {xml_coverage_report}\n")
    # get base path for generating test suite
    base_path = os.getcwd()
    suite = unittest.TestSuite()
    print("#" * 40)
    modules_under_test = []
    # can specify to only test a specific module
    if test_module != '':
        modules_under_test.append(test_module)
    else:
        modules_under_test = [os.path.join(base_path, module) for module in test_const.MODULES_FOR_UNIT_TESTS]
    # adding all modules_under_test to test suite
    for module_path in modules_under_test:
        module_test_path = os.path.join(module_path, 'tests/unit_tests')
        if os.path.isdir(module_test_path):
            suite.addTests(unittest.TestLoader().discover(module_test_path, pattern=file_pattern))
            print(f"Found test cases in module: {module_path}")
        else:
            print(f"No tests in module: {module_path}")
        print("#" * 40)
    print("Executing all test cases now...")
    cov = None
    if cover:
        cov = coverage.Coverage(
            source=modules_under_test,
            include=test_const.FILE_TYPES_FOR_UNIT_TESTS,
            omit=[test_const.TEST_FILE_PATTERN])
        cov.start()
    if generate_report:
        result = HtmlTestRunner.HTMLTestRunner(
            output=test_const.TEST_OUTPUT_PATH,
            verbosity=verbosity,
            failfast=stop_on_fail,
            report_name=test_const.UNIT_TESTS_REPORT_NAME,
            report_title=test_const.UNIT_TESTS_REPORT_TITLE,
            combine_reports=True).run(suite)
    else:
        result = unittest.TextTestRunner(verbosity=verbosity, failfast=stop_on_fail).run(suite)
    if cover:
        cov.stop()
        cov.report()
        if html_coverage_report:
            cov.html_report(
                title=test_const.UNIT_TESTS_COVERAGE_REPORT_TITLE,
                directory=os.path.join(test_const.TEST_OUTPUT_PATH,test_const.UNIT_TESTS_COVERAGE_REPORT_NAME))
        if xml_coverage_report:
            cov.xml_report(outfile=os.path.join(test_const.TEST_OUTPUT_PATH,test_const.UNIT_TESTS_COVERAGE_REPORT_NAME+".xml"))
    if result.wasSuccessful():
        print(f"Successfully executed all tests in all directories")
        return 0
    else:
        print("Failed test suite")
        return 1


@manager.command
def apitests(
        test_module='',
        file_pattern=test_const.API_TEST_FILE_PATTERN,
        stop_on_fail=False,
        verbosity=2,
        generate_report=False):
    """
    Runs all API tests Cases with this manager command
    """
    # convert string command line args if needed
    if type(verbosity) == str:
        verbosity = int(verbosity)
    print(f"Running API Tests with Args:\n"
        f"\ttest_module = {test_module}\n"
        f"\tfile_pattern = {file_pattern}\n"
        f"\tstop_on_fail = {stop_on_fail}\n"
        f"\tverbosity = {verbosity}\n"
        f"\tgenerate_report = {generate_report}\n")
    # get base path for generating test suite
    base_path = os.getcwd()
    suite = unittest.TestSuite()
    print("#" * 40)
    modules_under_test = []
    # can specify to only test a specific module
    if test_module != '':
        modules_under_test.append(test_module)
    else:
        modules_under_test = [os.path.join(base_path, module) for module in test_const.MODULES_FOR_API_TESTS]
    # adding all modules_under_test to test suite
    for module_path in modules_under_test:
        module_test_path = os.path.join(module_path, 'tests/api_tests')
        if os.path.isdir(module_test_path):
            suite.addTests(unittest.TestLoader().discover(module_test_path, pattern=file_pattern))
            print(f"Found test cases in module: {module_path}")
        else:
            print(f"No tests in module: {module_path}")
        print("#" * 40)
    print("Executing all test cases now...")
    if generate_report:
        result = HtmlTestRunner.HTMLTestRunner(
            output=test_const.TEST_OUTPUT_PATH,
            verbosity=verbosity,
            failfast=stop_on_fail,
            report_name=test_const.API_TESTS_REPORT_NAME,
            report_title=test_const.API_TESTS_REPORT_TITLE,
            combine_reports=True).run(suite)
    else:
        result = unittest.TextTestRunner(verbosity=verbosity,failfast=stop_on_fail).run(suite)
    if result.wasSuccessful():
        print(f"Successfully executed all tests in all directories")
        return 0
    else:
        print("Failed tests suite execution")
        return 1


@app.route("/redis-tests", methods=[const.GET])
def redis_test():
    try:
        redis_client.publish('tests', 'hello from workflow')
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
    from v2.batch import controller as v2_batch_controller
    from v2.batch_status import controller as v2_batch_status_controller
    from v2.medical_record import controller as v2_medical_record_controller
    from v2.medical_record_status import controller as v2_medical_record_status_controller
    from v2.ocr import controller as v2_ocr_controller
    from v2.encounter import controller as v2_encounter_controller
    from v2.encounter_status import controller as v2_encounter_status_controller
    from v2.attestation import controller as v2_attestation_controller
    from v2.label import controller as v2_label_controller
    from v2.icd_model_mapping import controller as v2_icd_label_controller
    from v2.reporting import controller as v2_reporting_controller
    from v2.errors import errors
    from dapr import controller as dapr_controller

    # Initialize Exception handling
    app.register_blueprint(errors.errors)

    # Initialize Routes
    app.register_blueprint(
        v2_batch_controller.batches, url_prefix="/v2/batch"
    )
    app.register_blueprint(
        v2_batch_status_controller.batch_status, url_prefix="/v2/batch-status"
    )
    app.register_blueprint(
        v2_label_controller.label, url_prefix="/v2/label"
    )
    app.register_blueprint(
        v2_icd_label_controller.icd_label, url_prefix="/v2/icd-label"
    )
    app.register_blueprint(
        v2_encounter_controller.encounter, url_prefix="/v2/encounter"
    )
    app.register_blueprint(
        v2_encounter_status_controller.encounter_status, url_prefix="/v2/encounter-status"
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
        v2_reporting_controller.reporting, url_prefix="/v2/reporting"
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
        spec.path(view=v2_medical_record_controller.reinstate_medical_record_request)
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
        spec.path(view=v2_encounter_controller.get_label_data_by_encounter_id_request)
        spec.path(view=v2_label_controller.get_all_label_meta_data)
        spec.path(view=v2_label_controller.get_label_meta_data_request)
        spec.path(view=v2_icd_label_controller.get_icd_label_meta_data_request)
        spec.path(view=v2_attestation_controller.post_attestation)
        spec.path(view=v2_attestation_controller.get_attestation_by_id_request)
        spec.path(view=v2_attestation_controller.post_escalation_attestation)
        spec.path(view=v2_attestation_controller.get_attestation_by_entity_id_request)
        spec.path(view=v2_medical_record_status_controller.update_medical_record_status_request)
        spec.path(view=v2_reporting_controller.save_encounter_patient_report_entry_request)

    # schedule job to update batch complete status
    from v2.batch.service import schedule_job_to_update_batch_status_for_completed_medical_records
    schedule_job_to_update_batch_status_for_completed_medical_records()

    manager.run()
