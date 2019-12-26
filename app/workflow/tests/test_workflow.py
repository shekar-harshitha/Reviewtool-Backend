# flake8: noqa
import unittest
import json
from flask_api import status
from workflow.views import get_workflow_id
import workflow.constants as app_constants
import workflow.tests.test_workflow_constants as test_constants 


class WorkFlowTestCase(unittest.TestCase):
    def test_get_workflow_invalid_label(self):
        response = get_workflow_id(test_constants.TEST_GET_WORKFLOW_ID_INVALID_LABEL)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_get_workflow_valid_label(self):
        response  = get_workflow_id(test_constants.TEST_GET_WORKFLOW_ID_VALID_LABEL)
        self.assertEqual(response[1], status.HTTP_200_OK)
if __name__ == '__main__':
    unittest.main()
