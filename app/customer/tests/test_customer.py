import unittest
from flask_api import status
from bson import ObjectId
from customer.views import get_customer_data
from customer.tests.test_customer_data import add_customer, remove_customer


class CustomerTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        customer_id = add_customer()
        cls.customer_object_id = customer_id
        cls.customer_invalid_object_id = str(ObjectId())
        cls.customer_not_existent_object_id = str(ObjectId())[:-2]

    def test_data_from_customer_collection_invalid_customer_id(self):
        response = get_customer_data(self.customer_invalid_object_id)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_data_from_customer_collection_valid_customer_id(self):
        response = get_customer_data(self.customer_object_id)
        self.assertEqual(response[1], status.HTTP_200_OK)

    def test_data_from_customer_collection_not_existent_customer_id(self):
        response = get_customer_data(self.customer_not_existent_object_id)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    @classmethod
    def tearDownClass(cls):
        remove_customer(cls.customer_object_id)


if __name__ == '__main__':
    unittest.main()
