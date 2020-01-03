import constants as microservice_constants
import icd.constants as app_constants
from manage import microservice_db
from bson import ObjectId
from icd.tests.test_icd_constants import ADD_PATIENT_TEST_PAYLOAD, ADD_ICD_TEST_PAYLOAD, ADD_STATUS_TEST_PAYLOAD


def add_patient_encounter_icd():
    patient_inserted = microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].insert_one(ADD_PATIENT_TEST_PAYLOAD)
    patient_object_id = patient_inserted.inserted_id

    encounter_inserted = microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION].insert_one(
        {
            microservice_constants.DOS_BOUNDARY_ID: 1,
            microservice_constants.PATIENT_MSID: patient_object_id,
        }
    )
    encounter_object_id = encounter_inserted.inserted_id

    icd_object_id = ObjectId()
    ADD_ICD_TEST_PAYLOAD[microservice_constants.MONGO_ID] = icd_object_id

    microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION].update_one(
        {
            microservice_constants.MONGO_ID: encounter_object_id
        },
        {
            microservice_constants.ADD_TO_SET:
                {
                    app_constants.ICDS: ADD_ICD_TEST_PAYLOAD
                }
        }
    )

    del ADD_ICD_TEST_PAYLOAD[microservice_constants.MONGO_ID]
    return str(patient_object_id), str(encounter_object_id), str(icd_object_id)


def remove_patient_encounter_icd(patient_object_id, encounter_object_id):
    microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(encounter_object_id)})

    microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(patient_object_id)})


def add_status():
    status_inserted = microservice_db[
        microservice_constants.STAGES_COLLECTION
    ].insert_one(ADD_STATUS_TEST_PAYLOAD)
    status_object_id = status_inserted.inserted_id
    return str(status_object_id)


def remove_status(status_object_id):
    microservice_db[
        microservice_constants.STAGES_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(status_object_id)})
