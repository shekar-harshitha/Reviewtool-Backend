from datetime import datetime
import patient.constants as app_constants

YEAR = datetime.now().year
ADD_PATIENT_TEST_PAYLOAD = {
    app_constants.YEAR: YEAR,
    app_constants.PATIENT_ID: "Test" + str(YEAR)
}