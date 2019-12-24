# flake8: noqa
import unittest
import json
from flask_api import status
from workflow_mangement_view.views import get_all_medical_charts
import workflow_mangement_view.constants as app_constants
import workflow_mangement_view.tests.test_workflow_mangement_view_constants as test_constants 


class WorkFlowMangementViewTestCase(unittest.TestCase):
    def test_get_all_medical_charts(self):
        response  = get_all_medical_charts(None)
        self.assertEqual(response[1], status.HTTP_200_OK)
if __name__ == '__main__':
    unittest.main()
