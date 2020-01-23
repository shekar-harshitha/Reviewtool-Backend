from bson import ObjectId
from datetime import datetime

import constants as microservice_constants
import encounter.constants as app_constants
from manage import microservice_db
import encounter.tests.test_encounter_constants as test_constants


def add_patient_zero_encounters():
    patient_inserted = microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].insert_one(test_constants.ADD_PATIENT_ZERO_ENCOUNTER_TEST_PAYLOAD)
    patient_object_id = patient_inserted.inserted_id

    return str(patient_object_id)


def add_patient_encounter_attestation():
    patient_inserted = microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].insert_one(test_constants.ADD_PATIENT_TEST_PAYLOAD)
    patient_object_id = patient_inserted.inserted_id

    encounter_inserted = microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION].insert_one(
        {
            microservice_constants.DOS_BOUNDARY_ID: 1,
            microservice_constants.PATIENT_MSID: patient_object_id,
            microservice_constants.ATTESTATION: test_constants.ADD_ATTESTATION,
        }
    )

    return str(patient_object_id), str(encounter_inserted.inserted_id)


def add_patient_encounter_finalreviewtool():
    patient_inserted = microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].insert_one(test_constants.ADD_PATIENT_TEST_PAYLOAD)
    patient_object_id = patient_inserted.inserted_id

    encounter_inserted = microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION].insert_one(
        {
            microservice_constants.DOS_BOUNDARY_ID: 1,
            microservice_constants.PATIENT_MSID: patient_object_id,
            app_constants.DOS: "12/11/2019",
            app_constants.DOB: "19901020",
            app_constants.PROVIDER: "John Smith",
            app_constants.PATIENT_NAME: "Sample Provider"
        }
    )

    return str(patient_object_id), str(encounter_inserted.inserted_id)


def add_encounter():
    patient_inserted = microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].insert_one(test_constants.ADD_PATIENT_TEST_PAYLOAD)
    patient_object__id = patient_inserted.inserted_id

    encounter_inserted = microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION].insert_one(
        {
            microservice_constants.DOS_BOUNDARY_ID: 1,
            microservice_constants.PATIENT_MSID: patient_object__id,
        }
    )
    encounter_object_id = encounter_inserted.inserted_id

    return str(patient_object__id), str(encounter_object_id)


def add_encounter_position():
    patient_inserted = microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].insert_one(test_constants.ADD_PATIENT_TEST_PAYLOAD)
    patient_object__id = patient_inserted.inserted_id

    encounter_inserted = microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION].insert_one(
        {
            microservice_constants.DOS_BOUNDARY_ID: 1,
            microservice_constants.PATIENT_MSID: patient_object__id,
            app_constants.POSITIONS_LIST: {
                app_constants.START_PAGE_ID : ObjectId()
            }
        }
    )
    encounter_object_id = encounter_inserted.inserted_id

    return str(patient_object__id), str(encounter_object_id)


def remove_encounter(patient_inserted):
    microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION
    ].delete_one({microservice_constants.PATIENT_MSID: ObjectId(patient_inserted)})

    microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(patient_inserted)})


def add_patient_encounters():
    patient_inserted = microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].insert_one(test_constants.ADD_PATIENT_TEST_PAYLOAD)
    patient_object_id = patient_inserted.inserted_id

    microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION].insert_one(
        {
            microservice_constants.DOS_BOUNDARY_ID: 1,
            microservice_constants.PATIENT_MSID: patient_object_id,
        }
    )

    microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION].insert_one(
        {
            microservice_constants.DOS_BOUNDARY_ID: 2,
            microservice_constants.PATIENT_MSID: patient_object_id,
        }
    )

    return str(patient_object_id)


def remove_patient_encounters(patient_object_id):
    microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION
    ].delete_one({microservice_constants.PATIENT_MSID: ObjectId(patient_object_id)})

    microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(patient_object_id)})


def add_user():
    user_inserted = microservice_db[
        microservice_constants.USERS_COLLECTION
    ].insert_one(test_constants.ADD_USER_TEST_PAYLOAD)
    user_object_id = user_inserted.inserted_id
    return str(user_object_id)


def remove_user(user_object_id):
    microservice_db[
        microservice_constants.USERS_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(user_object_id)})


def add_status():
    status_inserted = microservice_db[
        microservice_constants.STAGES_COLLECTION
    ].insert_one(test_constants.ADD_STATUS_TEST_PAYLOAD)
    status_object_id = status_inserted.inserted_id
    return str(status_object_id)


def remove_status(status_object_id):
    microservice_db[
        microservice_constants.STAGES_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(status_object_id)})


def add_page(patient_object_id):
    page_inserted = microservice_db[
        microservice_constants.PAGE_COLLECTION
    ].insert_one({
        microservice_constants.TIME_STAMP: datetime.now(),
        microservice_constants.PATIENT_OBJECT_ID: ObjectId(patient_object_id),
        microservice_constants.CONTENT: "added at" + str(datetime.now())
    })
    return str(page_inserted.inserted_id)


def remove_page(page_object_id):
    microservice_db[
        microservice_constants.PAGE_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(page_object_id)})
