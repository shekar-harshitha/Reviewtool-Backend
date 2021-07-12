import unittest
from unittest.mock import patch
import mongomock
# system under test imports
from app.login_configurations.models import get_all_users, get_user, get_colors, get_all_stages, \
    get_service_configurations
from config import Config
from test.test_helper import set_logger
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
sut_config = Config()

from manage import microservice_db as mongodb_client


class TestLoginConfigurationsModels(unittest.TestCase):

    log = set_logger("Login Configurations Models Tests")

    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up login configurations models tests")
        cls.mock_data = setupMockData(mongodb_client)

    def test_get_all_users(self):
        # arrange:
        # act:
        resp = get_all_users()
        # assert:
        expected_user_ids = sorted(list(mongodb_client['users'].find().distinct('_id')))
        actual_user_ids = sorted(list([u['_id'] for u in resp]))
        self.assertEqual(expected_user_ids, actual_user_ids)

    def test_get_user(self):
        # arrange:
        key_arg = {'_id': self.mock_data.qa_coder_user['_id']}
        # act:
        resp = get_user(key_arg)
        # assert:
        self.assertEqual(self.mock_data.qa_coder_user['_id'], resp['_id'])

    def test_get_colors(self):
        # arrange:
        key_arg = {}
        # act:
        resp = get_colors(key_arg)
        # assert:
        expected_colors = [
            {'color': '#FFCDD2', 'tag': 'dosboundary'},
             {'color': '#D1C4E9', 'tag': 'section'},
             {'color': '#B3E5FC', 'tag': 'date_time'},
             {'color': '#A5D6A7', 'tag': 'code'},
             {'color': '#FFE082', 'tag': 'ftf'},
             {'color': '#FFCCBC', 'tag': 'dob'},
             {'color': '#FFF176', 'tag': 'patname'},
             {'color': '#FFF59D', 'tag': 'sig'},
             {'color': '#D0ECE7', 'tag': 'procred'},
             {'color': '#DCE775', 'tag': 'dos'},
             {'color': '#FFCDD2', 'tag': 'dosboundary'},
             {'color': '#CE93D8', 'tag': 'section'},
             {'color': '#BBDEFB', 'tag': 'date_time'},
             {'color': '#A5D6A7', 'tag': 'code'},
             {'color': '#DCE775', 'tag': 'ftf'},
             {'color': '#FFF176', 'tag': 'dob'},
             {'color': '#FFAB91', 'tag': 'patname'},
             {'color': '#E0F7FA', 'tag': 'sig'},
             {'color': '#FFCA28', 'tag': 'procred'},
             {'color': '#80DEEA', 'tag': 'dos'}
        ]
        expected_colors = sorted(expected_colors, key=lambda ec: (ec.get('color'), ec.get('tag')))
        actual_colors = sorted(
            [{'color': ec['color'], 'tag': ec['tag']} for ec in resp],
            key=lambda ec: (ec.get('color'), ec.get('tag'))
        )
        self.assertListEqual(expected_colors, actual_colors)

    def test_get_all_stages(self):
        # arrange:
        # act:
        resp = get_all_stages()
        # assert:
        expected_stages = sorted([
            'Complete',
            'Deleted',
            'Escalated',
            'Final Review Audit Required',
            'Final Review Complete',
            'Final Review Deleted',
            'Final Review in Progress',
            'ICD Extraction Complete',
            'ICD Extraction in Progress',
            'In Progress',
            'New',
            'OCR Complete',
            'OCR Failure',
            'OCR in Progress',
            'Rejected',
            'Soft Reject',
            'Submitted',
            'VR Validation Complete',
            'VR Validation in Progress',
            'Visit Recognition Complete',
            'Visit Recognition in Progress',
            'Waiting for Final Review',
            'Waiting for VR Validation'
        ])
        actual_stages = sorted([s['label'] for s in resp])
        self.assertListEqual(expected_stages, actual_stages)

    def test_get_service_configurations(self):
        # arrange:
        expected_service_configs = {
            'OCR': {
                "bold_threshold": 0.95,
                "wait_time": 0.1,
                "pdf_page_threshold": 500
            },
            'ReviewTool': {
                "page_threshold": 500,
                "timer": 45,
                "attestations": {
                    "clinicianSignature": "Signature Present?",
                    "credentials": "Credential Present?",
                    "patientDob": "Patient DOB Present?",
                    "patientName": "Patient Name Matches?"
                }
            }
        }
        for service, expected_config in expected_service_configs.items():
            with self.subTest(service=service):
                key_arg = {'service': service}
                # act:
                resp = get_service_configurations(key_arg)
                # assert:
                self.assertDictEqual(expected_config, resp['configurations'])

    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down login configurations models tests")
        tearDownMockData(mongodb_client)



if __name__ == '__main__':
    unittest.main()