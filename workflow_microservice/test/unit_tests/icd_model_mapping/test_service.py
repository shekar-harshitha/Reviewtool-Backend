import unittest
import test.constants as tc
from parameterized import parameterized
from unittest.mock import patch, Mock, call, MagicMock
from test.setup_mock_data import (
    setupMockData, tearDownMockData, resetMockData
)
# system under test imports
from config import Config
from test.test_helper import set_logger

sut_config = Config()
import constants as sut_const
import app.icd_model_mapping.constants as mut_const
from app.icd_model_mapping.service import (
    generate_icd_label_meta_data,
)


class TestICDModelMappingService(unittest.TestCase):

    log = set_logger("ICD Model Mapping Service Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up ICD model mapping service tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down ICD model mapping service tests")


if __name__ == '__main__':
    unittest.main()