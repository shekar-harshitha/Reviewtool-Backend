from bson import ObjectId

import constants as microservice_constants
from manage import microservice_db
from app.workflow.tests.test_workflow_contants import LABEL_NAME


def add_label():
    inserted = microservice_db[
        microservice_constants.STAGES_COLLECTION
    ].insert_one({
        microservice_constants.LABEL: LABEL_NAME
    })

    return str(inserted.inserted_id)


def remove_label(object_id):
    microservice_db[
        microservice_constants.STAGES_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(object_id)})