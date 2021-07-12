import logging as log
import logging.handlers as handlers
import sys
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
import app.authentication.constants as auth_const
from flask_script import Manager
from flask_mail import Mail
import flask_excel
from flask_swagger_ui import get_swaggerui_blueprint
from pymongo import MongoClient
import redis
import constants as const
import test.constants as test_const
from config import Config


def create_app():
    flask_app = Flask(__name__)
    flask_app.config.from_object(Config)
    mongodb_connection_string = \
        "mongodb://" + \
        flask_app.config.get(const.MONGO_USER) + \
        ":" + \
        flask_app.config.get(const.MONGO_PASSWORD) + \
        "@" + \
        flask_app.config.get(const.MONGO_IP) + \
        ":" + \
        flask_app.config.get(const.MONGO_PORT) + \
        "/"
    mongo_client = MongoClient(mongodb_connection_string)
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
    # init_apispec(workflow_microservice)
    app.run(
        debug=app.config.get(const.DEBUG),
        host=app.config.get(const.HOST_IP),
        port=app.config.get(const.HOST_PORT),
    )


@manager.command
def test(
        test_type='unit_tests',
        module='',
        file_pattern=test_const.UNIT_TEST_FILE_PATTERN,
        stop_on_fail=False,
        verbosity=2,
        generate_report=False
):
    """
    Runs all unit test Cases with this manager command
    """
    # test imports
    import HtmlTestRunner
    import unittest
    # convert string command line args if needed
    if type(verbosity) == str:
        verbosity = int(verbosity)
    print(f"Running {test_type.upper()} with Args:\n"
          f"\ttest_type = {test_type}\n"
          f"\tmodule = {module}\n"
          f"\tfile_pattern = {file_pattern}\n"
          f"\tstop_on_fail = {stop_on_fail}\n"
          f"\tverbosity = {verbosity}\n"
          f"\tgenerate_report = {generate_report}\n")
    # get base path for generating test suite
    suite = unittest.TestSuite()
    print("#"*50+"\n"+f"RUNNING {test_type.upper()}"+"\n"+"#"*50)
    # can specify to only test a specific module
    if module != '':
        suite.addTests(unittest.TestLoader().discover(module, pattern=file_pattern))
    else:
        test_dir = test_const.UNIT_TESTS_DIR if test_type == 'unit_tests' else test_const.API_TESTS_DIR
        suite.addTests(unittest.TestLoader().discover(test_dir, pattern=file_pattern))
    print("Executing all test cases now...")
    if generate_report:
        result = HtmlTestRunner.HTMLTestRunner(
            output=test_const.TEST_OUTPUT_PATH,
            verbosity=verbosity,
            failfast=stop_on_fail,
            report_name=test_const.UNIT_TESTS_REPORT_NAME
                if test_type == 'unit_tests' else test_const.API_TESTS_REPORT_NAME,
            report_title=test_const.UNIT_TESTS_REPORT_TITLE
                if test_type == 'unit_tests' else test_const.API_TESTS_REPORT_TITLE,
            combine_reports=True).run(suite)
    else:
        result = unittest.TextTestRunner(verbosity=verbosity, failfast=stop_on_fail).run(suite)
    if result.wasSuccessful():
        print(f"Successfully executed all test in all directories")
        return 0
    else:
        print("Failed test suite")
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


@app.route("/prestop", methods=[const.GET])
def prestop():
    """
    Hook for pod termination
    :return: json
    """
    print("Workflow pod has terminated.", flush=True)
    return json.dumps({'success': True}), 200, {'ContentType': 'application/json'}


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
    from app.authentication import controller as authentication_contoller
    from app.login_configurations import controller as login_configuration_controller
    from app.workflow import controller as workflow_controller
    from app.batch import controller as v2_batch_controller
    from app.batch_status import controller as v2_batch_status_controller
    from app.medical_record import controller as v2_medical_record_controller
    from app.medical_record_status import controller as v2_medical_record_status_controller
    from app.ocr import controller as v2_ocr_controller
    from app.encounter import controller as v2_encounter_controller
    from app.label_position import controller as label_position_controller
    from app.encounter_status import controller as v2_encounter_status_controller
    from app.attestation import controller as v2_attestation_controller
    from app.label import controller as v2_label_controller
    from app.icd_model_mapping import controller as v2_icd_label_controller
    from app.reporting import controller as v2_reporting_controller
    from app.errors import errors
    from app.dapr import controller as dapr_controller
    import app.workflow.constants as wf_status_consts
    from app.login_configurations.views import get_stages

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
        label_position_controller.label_position, url_prefix="/label-position"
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
        workflow_controller.workflow, url_prefix="/workflow"
    )
    app.register_blueprint(
        authentication_contoller.auth, url_prefix="/auth"
    )
    app.register_blueprint(
        login_configuration_controller.login_config, url_prefix="/user-config"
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
        spec.path(view=v2_medical_record_controller.get_medical_records_for_workflow_request)
        spec.path(view=v2_medical_record_controller.update_medical_record)
        spec.path(view=v2_medical_record_controller.reinstate_medical_record_request)
        spec.path(view=v2_medical_record_controller.reprocess_medical_record_request)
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
        spec.path(view=v2_encounter_controller.delete_icd_label_on_encounter_request)
        spec.path(view=label_position_controller.get_labels_positions_for_encounter)
        spec.path(view=label_position_controller.get_labels_positions_for_medical_record)
        spec.path(view=label_position_controller.get_annotations_for_encounter)
        spec.path(view=label_position_controller.get_annotations_for_medical_record)
        spec.path(view=label_position_controller.viewing_next_label_location)
        spec.path(view=label_position_controller.deleting_all_label_locations)
        spec.path(view=v2_label_controller.get_all_label_meta_data)
        spec.path(view=v2_label_controller.get_label_meta_data_request)
        spec.path(view=v2_icd_label_controller.get_icd_label_meta_data_request)
        spec.path(view=v2_attestation_controller.post_attestation)
        spec.path(view=v2_attestation_controller.get_attestation_by_id_request)
        spec.path(view=v2_attestation_controller.post_escalation_attestation)
        spec.path(view=v2_attestation_controller.get_attestation_by_entity_id_request)
        spec.path(view=v2_medical_record_status_controller.update_medical_record_status_request)
        spec.path(view=v2_medical_record_status_controller.get_medical_record_state_history)
        spec.path(view=v2_medical_record_status_controller.get_workflow_status_of_records_assigned_to_user_request)
        spec.path(view=v2_medical_record_status_controller.get_workflow_status_of_records_in_a_batch_request)
        spec.path(view=v2_reporting_controller.save_encounter_patient_report_entry_request)

    # schedule job to update batch complete status
    from app.batch.service import schedule_job_to_update_batch_status_for_completed_medical_records
    schedule_job_to_update_batch_status_for_completed_medical_records()

    # schedule job to move current batch data to history when batches are submitted
    from app.batch.service import schedule_job_to_move_batch_data_to_history_for_submitted_batches
    schedule_job_to_move_batch_data_to_history_for_submitted_batches()

    manager.run()
