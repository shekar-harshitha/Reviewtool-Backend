# flake8: noqa
import unittest
import json
from flask_api import status
from customer.views import get_customer_data
import customer.constants as app_constants
import customer.tests.test_customer_constants as test_constants 


class CustomerTestCase(unittest.TestCase):
    def test_data_from_customer_collection_invalid_customer_id(self):
        response = get_customer_data(test_constants.TEST_DATA_FROM_CUSTOMER_COLLECTION_INVALID_CUSTOMER_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    def test_data_from_customer_collection_not_existent_customer_id(self):
        response  = get_customer_data(test_constants.TEST_DATA_FROM_CUSTOMER_COLLECTION_NOT_EXISTENT_CUSTOMER_ID)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    def test_data_from_customer_collection_valid_customer_id(self):
        response  = get_customer_data(test_constants.TEST_DATA_FROM_CUSTOMER_COLLECTION_VALID_CUSTOMER_ID)
        self.assertEqual(response[1], status.HTTP_200_OK)
if __name__ == '__main__':
    unittest.main()
