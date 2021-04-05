import unittest
# system under test imports
from config import Config
from test.test_helper import set_logger

sut_config = Config()


class TestLoginConfigurationsViews(unittest.TestCase):

    log = set_logger("Login Configurations Views Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up login configurations views tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down login configurations views tests")



if __name__ == '__main__':
    unittest.main()