import unittest
import xml.etree.ElementTree as ET
import nlp.constants as app_constants
from nlp.parser import parse_xml_codes


class ParserTest(unittest.TestCase):

    def test_parse_xml_codes(self):
        response = parse_xml_codes(app_constants.TEST_XML_STRING_LITERAL)
        print('TESTING PARSER...')
        self.assertEqual(response, app_constants.TEST_PARSE_XML_CODE)


if __name__ == '__main__':
    unittest.main()
