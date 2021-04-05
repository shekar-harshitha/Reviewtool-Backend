import unittest

from test.test_helper import set_logger


class TestAuthenticationViews(unittest.TestCase):

    log = set_logger("Authentication Views Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up authentication views tests")


    @unittest.skip("shell test")
    def test_shell(self):
        pass


    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down authentication views tests")



if __name__ == '__main__':
    unittest.main()