# flake8: noqa
"""
This file contains constants.
"""
from enum import Enum

# Class for tags that are to be evaluated by a parser.
class XmlTags(Enum):
    DOCUMENT_TAG = '<document>'
    DOCUMENT_CLOSE_TAG = '</document>'
    DOS_BOUNDARY_TAG = 'dosboundary'
    DOS_BOUNDARY_ID_ATTRIB = 'id'
    DOS_TAG = 'dos'
    CODE_TAG = 'code'
    DOB_TAG = 'dob'
    PATIENT_NAME_TAG = 'patname'
    PROVIDER_TAG = 'procred'
    DATETIME = 'date_time'

# General
TEXT = 'text'

# Regex
DOS_BOUNDARY_ATTRIB_REGEX = r' ' + str(XmlTags.DOS_BOUNDARY_ID_ATTRIB) + r'=\d*'
DOS_BOUNDARY_REGEX = '<' + str(XmlTags.DOS_BOUNDARY_TAG) + \
    DOS_BOUNDARY_ATTRIB_REGEX + '>(.*)</' + str(XmlTags.DOS_BOUNDARY_TAG) + '>'
TEXT_TAG_REGEX = r'(<text(\s*font_bg=(\'|")(\s*\d{1,3}\s*,){2}\s*\d{1,3}\s*(\'|"))?>|</text>)'
IGNORE_TAG_REGEX = r'<ignore>.*</ignore>'
DATE_REGEX = r'\d{1,2}/\d{1,2}/\d{2,4}'
EMPTY_STRING = ''

# Logs
XML_PARSE_SUCCESS = 'XML has been parsed successfully.'
DOS_BOUNDARY_FOUND = 'DOS boundary found, ID: '
CODES_PARSE_SUCCESS = 'Codes parsed successfully.'
PATIENT_INFO_PARSE_SUCCESS = 'Patient name and dob parsed successfully.'
PROVIDER_INFO_PARSE_SUCCESS = 'Provider name parsed successfully.'
