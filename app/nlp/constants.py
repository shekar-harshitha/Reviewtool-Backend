# flake8: noqa
"""
This file contains constants.
"""

# Tag
DOCUMENT_TAG = '<document>'
DOCUMENT_CLOSE_TAG = '</document>'

# DOS Boundary and its children tags.
DOS_BOUNDARY_TAG = 'dosboundary'
DOS_BOUNDARY_ID_ATTRIB = 'id'
DOS_TAG = 'dos'
CODES_LIST = [
    'icd'
]
CODE_TAG = 'code'

# Patient basic information tag.
DOB_TAG = 'dob'
PATIENT_NAME_TAG = 'patname'

# Provider information
PROVIDER_TAG = 'procred'

# General
TEXT = 'text'
DATETIME = 'date_time'

# Regex
DOS_BOUNDARY_ATTRIB_REGEX = r' ' + DOS_BOUNDARY_ID_ATTRIB + r'=\d*'
DOS_BOUNDARY_REGEX = '<' + DOS_BOUNDARY_TAG + \
    DOS_BOUNDARY_ATTRIB_REGEX + '>(.*)</' + DOS_BOUNDARY_TAG + '>'
TEXT_TAG_REGEX = r'(<text(\s*font_bg=(\'|")(\s*\d{1,3}\s*,){2}\s*\d{1,3}\s*(\'|"))?>|</text>)'
DATE_REGEX = r'\d{1,2}/\d{1,2}/\d{2,4}'
EMPTY_STRING = ''
