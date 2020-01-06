from bson import ObjectId

import constants as microservice_constants
from manage import microservice_db
from customer.tests.test_customer_constants import ADD_CUSTOMER_TEST_PAYLOAD


def add_customer():
    inserted = microservice_db[
        microservice_constants.CUSTOMERS_COLLECTION
    ].insert_one(ADD_CUSTOMER_TEST_PAYLOAD)

    return str(inserted.inserted_id)


def remove_customer(object_id):
    microservice_db[
        microservice_constants.CUSTOMERS_COLLECTION
    ].delete_one({microservice_constants.MONGO_ID: ObjectId(object_id)})

