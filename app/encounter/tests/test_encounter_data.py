from bson import ObjectId

import constants as microservice_constants
from manage import microservice_db
from encounter.tests.test_encounter_constants import ADD_PATIENT_TEST_PAYLOAD


def add_encounter():
    patient_inserted = microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].insert_one(ADD_PATIENT_TEST_PAYLOAD)
    patient_object__id = patient_inserted.inserted_id

    encounter_inserted = microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION].insert_one(
        {
            "DOSBoundaryID": 1,
            "patientObjectId": patient_object__id,
        }
    )
    encounter_object_id = encounter_inserted.inserted_id

    return str(patient_object__id), str(encounter_object_id)


def remove_encounter(patient_inserted, encounter_object_id):
    response = (microservice_db[
        microservice_constants.ENCOUNTER_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(encounter_object_id)}))
    print(response.raw_result)


    microservice_db[
        microservice_constants.PATIENT_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(patient_inserted)})

