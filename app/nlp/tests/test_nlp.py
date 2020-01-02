import unittest
import nlp.tests.tests_nlp_constants as test_constants
from nlp.parser import parse_xml_codes


class ParserTest(unittest.TestCase):

    def test_parse_xml_codes(self):
        response = parse_xml_codes(test_constants.TEST_XML_STRING_LITERAL)
        print('TESTING PARSER...')
        print(response)
        self.assertEqual(response, test_constants.TEST_PARSE_XML_CODE)


if __name__ == '__main__':
    unittest.main()
