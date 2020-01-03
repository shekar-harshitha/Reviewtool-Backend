from bson import ObjectId

import constants as microservice_constants
from manage import microservice_db
import workflow_mangement_view.tests.test_workflow_management_view_constants as test_constants


def add_patient():
    patient_inserted = microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].insert_one(test_constants.ADD_PATIENT_TEST_PAYLOAD)
    patient_object_id = patient_inserted.inserted_id

    microservice_db[
        microservice_constants.PATIENT_RECORD_COLLECTION
    ].insert_one({
        microservice_constants.PATIENT_MSID: patient_object_id
    })

    return str(patient_object_id)


def remove_patient(patient_object_id):
    microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(patient_object_id)})

    microservice_db[
        microservice_constants.PATIENT_RECORD_COLLECTION
    ].delete_one({microservice_constants.PATIENT_MSID: ObjectId(patient_object_id)})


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


def add_state():
    status_inserted = microservice_db[
        microservice_constants.STAGES_COLLECTION
    ].insert_one(test_constants.ADD_STATUS_TEST_PAYLOAD)
    status_object_id = status_inserted.inserted_id
    return str(status_object_id)


def remove_state(status_object_id):
    microservice_db[
        microservice_constants.STAGES_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(status_object_id)})
