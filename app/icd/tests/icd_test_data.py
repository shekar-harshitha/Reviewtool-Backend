import constants as microservice_constants
from manage import microservice_db
import datetime
from bson import ObjectId


def populate_encounters():
    patients = microservice_db[microservice_constants.PATIENT_COLLECTION]\
        .find().limit(3)
    icd_index = 0
    encounter_ids = list()

    for patient in patients:
        page_id_list = list()
        patient_object_id = patient["_id"]

        for i in range(4):
            inserted = microservice_db[
                microservice_constants.PAGE_COLLECTION].insert_one(
                {
                    "timeStamp": str(datetime.datetime.now()),
                    "patientObjectId": patient_object_id,
                    "content": f"text for {patient_object_id} - page {i}"
                }
            )
            page_object_id = inserted
            page_id_list.append(page_object_id)

        page_index = 0

        for i in range(2):
            inserted = microservice_db[
                microservice_constants.ENCOUNTER_COLLECTION].insert_one(
                {
                    "DOSBoundaryID": i+1,
                    "patientObjectId": patient_object_id,
                    "positions": {
                        "startPageId": page_id_list[page_index].inserted_id,
                        "endPageId": page_id_list[page_index+1].inserted_id
                    },
                    "icds": [
                        {
                            microservice_constants.MONGO_ID:  ObjectId(),
                            "icd": "E19.9"+str(i),
                            "hcc": "HCC09"+str(i),
                            "confidence": i+80
                        }
                    ]
                }
            )
            encounter_object_id = inserted.inserted_id
            encounter_ids.append(str(encounter_object_id))
            icd_index += 1
            page_index += 1

    return encounter_ids

