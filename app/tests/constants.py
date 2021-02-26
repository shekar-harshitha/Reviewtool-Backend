
TEST_OUTPUT_PATH='./tests/output/'
API_TESTS_REPORT_NAME = "api_tests_report"
API_TESTS_REPORT_TITLE = 'API Tests Report'
MODULES_TO_TEST = [
    'authentication/',
    'dapr/',
    'login_configurations/',
    'v2/attestation/',
    'v2/batch/',
    'v2/batch_status/',
    'v2/encounter/',
    'v2/encounter_status/',
    'v2/icd_model_mapping/',
    'v2/label/',
    'v2/medical_record/',
    'v2/medical_record_status/',
    'v2/ocr/',
    'v2/reporting/',
]

MODULES_FOR_API_TESTS = MODULES_FOR_UNIT_TESTS = MODULES_TO_TEST # note could change
UNIT_TESTS_REPORT_NAME = "unit_tests_report"
UNIT_TESTS_REPORT_TITLE = 'Unit Tests Report'
UNIT_TESTS_COVERAGE_REPORT_NAME = "unit_tests_with_coverage_report"
UNIT_TESTS_COVERAGE_REPORT_TITLE = 'Unit Tests Coverage Report'
TEST_FILE_PATTERN = '*/test_*.py'
FILE_TYPES_FOR_UNIT_TESTS = ['*/models.py','*/service.py','*/views.py']
UNIT_TEST_FILE_PATTERN = "test_*.py"
API_TEST_FILE_PATTERN = "test_*.py"

HOST_SERVER = "http://localhost:5000"

COLLECTIONS = {
    'users':'users',
    'batches':'batches',
    'medical_records':'patients',
    'ocr':'pages',
    'labels':'labels',
    'encounters':'encounters',
}

ADMIN_CLAIMS = {
    "type":"Admin",
    "role":"Admin"
}

CODER_CLAIMS = {
    "type":"Reviewer",
    "role":"RA Coder"
}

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

SECURE_ENDPOINTS = [
    ("/auth/get-users",'get'),
    ("/auth/get-user/<user_id>",'get'),
    ("/auth/add-user",'post'),
    ("/auth/edit-user/<user_id>",'put'),
    ("/auth/remove-user/<user_id>",'put'),
    ("/auth/change-password",'put'),
]

BATCH_PATHS = {
    'create_batch':'/v2/batch/',
    'get_batches':'/v2/batch',
    'get_batch':'/v2/batch/<batch_id>',
    'update_batch':'/v2/batch/<batch_id>',
    'get_batch_medical_records':'/v2/batch/<batch_id>/medical-records',
    'get_batches_by_workflow':'/v2/batch/batch-status/<workflow_id>',
    'generate_batch_report':'/v2/batch/generate-batch-report/<batch_id>'
}

MEDICAL_RECORD_PATHS = {
    'create_medical_record':'/v2/medical-record/',
    'get_medical_records':'/v2/medical-record/',
    'get_medical_record':'/v2/medical-record/<medical_record_id>',
    'update_medical_record':'/v2/medical-record/<medical_record_id>',
    'get_medical_record_pdf':'/v2/medical-record/get-pdf/<medical_record_id>',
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



