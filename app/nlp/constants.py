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
TEXT_TAG_REGEX = r'(<text(\s*id=(\'|"|\\\"|\\\')(\d*)(\'|"|\\\"|\\\'))?>|</text>)'
IGNORE_TAG_REGEX = r'<ignore>.*</ignore>'
DATE_REGEX = r'\d{1,2}/\d{1,2}/\d{2,4}'
EMPTY_STRING = ''

# Logs
XML_PARSE_SUCCESS = 'XML has been parsed successfully.'
DOS_BOUNDARY_FOUND = 'DOS boundary found, ID: '
CODES_PARSE_SUCCESS = 'Codes parsed successfully.'
PATIENT_INFO_PARSE_SUCCESS = 'Patient name and dob parsed successfully.'
PROVIDER_INFO_PARSE_SUCCESS = 'Provider name parsed successfully.'

# save nlp data api constants
REQUEST_BODY_EMPTY = "Request Body is empty"
PATIENT_ID_EMPTY = "Patient id is empty."

ATTRIBUTES_INVALID = "Invalid attributes"
PATIENT_DATA_ADDED = "patient data added"
UPDATE_ERROR = 'error updating page id '
SUCCESS_MESSAGE = 'page id updated successfully. New entry added to edit ' \
                  'history '

ERROR = "error"
NOT_FOUND = " not found"
MONGO_ID = '_id'

PATIENT_ID = "patientId"
PAGE_NUMBER = 'page'
YEAR = 'year'
TIME_STAMP = 'timeStamp'
PAGE_TEXT = 'pageText'
PAGE_ID = 'pageId'
CONTENT = 'content'

PATIENT_RECORD_LIST = 'recordContent'

AGGREGATE_UNWIND = '$unwind'
AGGREGATE_RECORD_CONTENT = '$recordContent'
AGGREGATE_MATCH = '$match'
RECORD_CONTENT_PAGE = 'recordContent.page'
AGGREGATE_PROJECT = '$project'

AGGREGATE_RECORD_PAGE_ID = '$recordContent.pageId'

PATIENT_OBJECT_ID_KEY = '_id'
RECORD_CONTENT_PAGE_ID_KEY = 'recordContent.pageId'
UPDATE_SET = '$set'
RECORD_CONTENT_PAGE_ID_FIELD = 'recordContent.$.pageId'
UPDATE_ADD_TO_SET = '$addToSet'
RECORD_CONTENT_EDIT_HISTORY_FIELD = 'recordContent.$.editHistory'
SERVICE_KEY = 'service'
SERVICE_REVIEW_TOOL = 'Review Tool'
SERVICE_NLP = 'NLP'
VALUE_KEY = 'value'
INDEX = 0


# view
TOTAL_PAGES = "totalPages"
CALLER = "caller"
REVIEW = "Review"
NLP_API_INVOKED_SUCCESSFULLY = "NLP API invoked successfully"

# view and model
PDF_PAGES = "pdfPages"

MONGO_UPDATED = "updatedExisting"