import unittest
from flask_api import status
from app.workflow.views import get_workflow_id
from app.workflow.tests.test_workflow_data import add_label, remove_label
from app.workflow.tests.test_workflow_contants import LABEL_NAME


class WorkFlowTestCase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        label_id = add_label()
        cls.label_object_id = label_id
        cls.label = LABEL_NAME
        cls.invalid_label = LABEL_NAME + LABEL_NAME

    def test_get_workflow_invalid_label(self):
        response = get_workflow_id(self.invalid_label)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_get_workflow_valid_label(self):
        response = get_workflow_id(self.label)
        self.assertEqual(response[1], status.HTTP_200_OK)

    @classmethod
    def tearDownClass(cls):
        remove_label(cls.label_object_id)


if __name__ == '__main__':
    unittest.main()
