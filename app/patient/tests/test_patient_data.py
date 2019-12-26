from bson import ObjectId

import constants as microservice_constants
from manage import microservice_db
from patient.tests.test_patient_constants import ADD_PATIENT_TEST_PAYLOAD


def add_patient():
    inserted = microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].insert_one(ADD_PATIENT_TEST_PAYLOAD)

    return str(inserted.inserted_id)


def remove_patient(object_id):
    microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(object_id)})

