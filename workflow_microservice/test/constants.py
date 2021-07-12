
TEST_OUTPUT_PATH='./tests/output/'
API_TESTS_REPORT_NAME = "api_tests_report"
API_TESTS_REPORT_TITLE = 'API Tests Report'
UNIT_TESTS_DIR = "test/unit_tests"
API_TESTS_DIR = "test/api_tests"

MODULES_TO_TEST = [
    'authentication/',
    'dapr/',
    'login_configurations/',
    'app/attestation/',
    'app/batch/',
    'app/batch_status/',
    'app/encounter/',
    'app/encounter_status/',
    'app/icd_model_mapping/',
    'app/label/',
    'app/medical_record/',
    'app/medical_record_status/',
    'app/ocr/',
    'app/reporting/',
]

UNIT_TESTS_REPORT_NAME = "unit_tests_report"
UNIT_TESTS_REPORT_TITLE = 'Unit Tests Report'
UNIT_TESTS_COVERAGE_REPORT_NAME = "unit_tests_with_coverage_report"
UNIT_TESTS_COVERAGE_REPORT_TITLE = 'Unit Tests Coverage Report'
TEST_FILE_PATTERN = '*/test_*.py'
FILE_TYPES_FOR_UNIT_TESTS = ['*/models.py','*/service.py','*/views.py']
UNIT_TEST_FILE_PATTERN = "test_*.py"
API_TEST_FILE_PATTERN = "test_*.py"

HOST_SERVER = "http://localhost:5000"

# mongodb collections
COLLECTIONS = {
    'users': 'users',
    'comments': 'comments',
    'comments_history': 'commentsHistory',
    'batches': 'batches',
    'batches_history': 'batchesHistory',
    'medical_records': 'patients',
    'medical_records_history': 'patientsHistory',
    'ocr':'pages',
    'ocr_history': 'pagesHistory',
    'labels': 'labels',
    'encounters': 'encounters',
    'encounters_history': 'encountersHistory',
    'attestations':'attestation',
    'attestations_history': 'attestationHistory',
    'icd_model_mapping': 'commercialModelMapping',
    'batch_status': 'batchStatus',
    'batch_status_history': 'batchStatusHistory',
    'medical_record_status': 'patientRecordStatus',
    'medical_record_status_history': 'patientRecordStatusHistory',
    'encounter_status': 'encounterStatus',
    'encounter_status_history': 'encounterStatusHistory',
    'reporting_icd': 'reportingIcd',
    'reporting_icd_history': 'reportingIcdHistory',
    'reporting_vr': 'reportingVr',
    'reporting_vr_history': 'reportingVrHistory',
    'reporting_reject': 'reportingReject',
    'reporting_reject_history': 'reportingRejectHistory',
    'workflows': 'workflows',
    'label_position': 'label_position',
    'label_position_history': 'label_positionHistory',
}


# JWT Claims Expected Values
ADMIN_CLAIMS = {
    "type":"Admin",
    "role":"Admin"
}

CODER_CLAIMS = {
    "type":"Reviewer",
    "role":"RA Coder"
}

###################################
# Workflow Microservice API PATHS #
###################################
MANAGE_PATHS = {
    'healthz':'/healthz',
    'open_api':'/open-api',
    'swagger':'/swagger',
    'redis_test':'/redis-tests'
}

AUTH_PATHS = {
    "login":"/auth/login",
    "forgot_password":"/auth/forgot-password",
    "get_users":"/auth/get-users",
    "get_user":"/auth/get-user/<user_id>",
    "add_user":"/auth/add-user",
    "edit_user":"/auth/edit-user/<user_id>",
    "remove_user":"/auth/remove-user/<user_id>",
    "change_password":"/auth/change-password",
}

BATCH_PATHS = {
    'create_batch':'/v2/batch/',
    'get_batches':'/v2/batch',
    'get_batch':'/v2/batch/<batch_id>',
    'update_batch':'/v2/batch/<batch_id>',
    'get_batch_medical_records':'/v2/batch/<batch_id>/medical-records',
    'get_batches_by_workflow':'/v2/batch/batch-status/<workflow_id>',
    'generate_batch_report':'/v2/batch/generate-batch-report/<batch_id>'
}

DAPR_PATHS = {
    'save_batch': '/dapr-save-batch',
    'update_batch': '/dapr-update-batch/<batch_id>',
    'update_batch_status': '/dapr-update-batch-status',
    'get_batch_status': '/dapr-get-batch-status/<batch_id>',
    'save_medical_record': '/dapr-save-medical-record',
    'update_medical_record': '/dapr-update-medical-record/<medical_record_id>',
    'save_ocr': '/dapr-create-ocr-page',
    'save_encounter': '/dapr-create-encounter',
    'encounter_icd_extraction': '/dapr-invoke-icd-extraction/<medical_record_id>',
    'get_vr_labels': '/dapr-get-labels',
    'get_encounter_ocr_pages': '/dapr-get-ocr-pages-by-encounter-id/<encounter_id>',
    'get_icd_label': '/dapr-get-icd-label',
    'add_icd_label_to_encounter': '/dapr-save-icd-labels/<encounter_id>',
    'update_mr_status': '/dapr-update-medical-record-status/<workflow_status_id>',
    'get_workflow_status': '/dapr-get-workflow-id/<label>',
    'get_encounter_boundries': '/dapr-get-encounter-boundaries/<encounter_id>',


}

MEDICAL_RECORD_PATHS = {
    'create_medical_record':'/v2/medical-record/',
    'get_medical_records':'/v2/medical-record/',
    'get_medical_record':'/v2/medical-record/<medical_record_id>',
    'update_medical_record':'/v2/medical-record/<medical_record_id>',
    'get_medical_record_pdf':'/v2/medical-record/get-pdf/<medical_record_id>',
    'reinstate_medical_record_request': '/v2/medical-record/reinstate/<medical_record_id>',
}

OCR_PATHS = {
    'create_ocr':'/v2/ocr/',
    'get_ocr':'/v2/ocr/<ocr_page_id>',
    'get_ocr_by_encounter_id':'/v2/ocr/encounter/<encounter_id>',
    'get_ocr_by_medical_record_id':'/v2/ocr/medical-record/<medical_record_id>',
}

ENCOUNTER_PATHS = {
    'create_encounter':'/v2/encounter/',
    'get_encounter':'/v2/encounter/get-encounter/<encounter_id>',
    'get_encounters_by_medical_record':'/v2/encounter/<medical_record_id>',
    'is_encounter_valid':'/v2/encounter/is-valid/<encounter_id>',
    'get_label_on_encounter':'/v2/encounter/label-detail/<encounter_id>/<label_id>',
    'put_labels_on_encounter':'/v2/encounter/update_label/<encounter_id>',
    'delete_icd_label_on_encounter':'/v2/encounter/update-icd-label/<encounter_id>/<label_id>',
    'put_icd_label_on_encounter':'/v2/encounter/update-icd-label/<encounter_id>/<label_id>',
    'post_icd_label_on_encounter':'/v2/encounter/update-icd-label/<encounter_id>/<label_id>',
}

LABELS_PATHS = {
    'get_labels':'/v2/label/',
    'get_label':'/v2/label/<label_id>'
}

ICD_MODEL_MAPPING_PATHS = {
    'get_icd_model_mappings':'/v2/icd-label/',
}

ATTESTATION_PATHS = {
    'get_attestation':'/v2/attestation/<attestation_id>',
    'get_attestation_by_entity':'/v2/attestation/entity-id/<entity_id>',
    'post_attestation':'/v2/attestation/',
    'post_attestation_escalation':'/v2/attestation/missing-entity',
}


BATCH_STATUS_PATHS = {
    'get_batch_status':'/v2/batch-status/batch/<batch_id>',
    'update_batch_status':'/v2/batch-status/',
}

MEDICAL_RECORD_STATUS_PATHS = {
    'update_medical_record_status':'/v2/medical-record-status/<workflow_status_id>',
    'get_medical_record_history':'/v2/medical-record-status/get-history/<medical_record_id>',
}

ENCOUNTER_STATUS_PATHS = {
    'get_encounter_status':'/v2/encounter-status/encounter/<encounter_id>',
    'update_encounter_status':'/v2/encounter-status/',
}

LOGIN_CONFIGURATONS_PATHS = {
    'get_login_configuration':'/user-config/login-configurations/<user_id>',
}

REPORTING_PATHS = {
    'get_output_report':'/v2/reporting/batch/<batch_id>/output-report',
    'get_reject_report':'/v2/reporting/batch/<batch_id>/reject-report',
    'get_encounter_vr_report':'/v2/reporting/encounter/<encounter_id>/patient',
    'create_encounter_vr_report':'/v2/reporting/encounter/<encounter_id>/patient',
    'put_encounter_vr_report':'/v2/reporting/encounter/<encounter_id>/patient',
    'delete_encounter_report': '/v2/reporting/encounter/<encounter_id>',
    'create_encounter_icd_report':'/v2/reporting/encounter/<encounter_id>/icd-code',
    'put_encounter_icd_report':'/v2/reporting/encounter/<encounter_id>/icd-code',
    'get_batches_for_report':'/v2/reporting/batches',
    'validate_medical_record_for_report': '/v2/reporting/validate-report/<medical_record_id>',
}


LABEL_POSITION_PATHS = {
    'get_encounter_labels': '/label-position/encounter-labels/<encounter_id>',
    'get_medical_record_labels': '/label-position/medical-record-labels/<medical_record_id>',
    'get_encounter_annotations': '/label-position/encounter-annotations/<encounter_id>',
    'get_medical_record_annotations': '/label-position/medical-record-annotations/<medical_record_id>',
    'view_next_label_location': '/label-position/view-next-label-location/<encounter_id>/<label_id>',
    'delete_all_label_locations': '/label-position/delete-all-label-locations/<encounter_id>/<label_id>',
}