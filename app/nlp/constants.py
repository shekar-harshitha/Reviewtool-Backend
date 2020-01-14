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
IGNORE_TAG_REGEX = r'<ignore>.*?</ignore>'
DATE_REGEX = r'\d{1,2}/\d{1,2}/\d{2,4}'
EMPTY_STRING = ''
BOLD_REGEX  = r'(<bold>|</bold>)'
TAB_REGEX = r'(<tab>|</tab>)'
HLINE_REGEX = r'(<hline>|</hline>)'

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

PATIENT_ID = "patientID"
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
FILE_NAME = "fileName"
PATIENT_ID = "patientID"
TOTAL_PAGES = "totalPages"
PATIENT_OBJECT_ID = "patientObjectID"
STATE = "state"
CALLER = "caller"
REVIEW = "Review"
NLP_API_INVOKED_SUCCESSFULLY = "NLP API invoked successfully"
READY_FOR_NLP = "Ready for NLP"
STATE_ID_GOT_FOR_DATA_PAYLOAD = "State id got for data payload: "
DATA_PAYLOAD_TO_BE_SENT_TO_KINESIS_STATUS_STREAM = "Data payload to be sent to kinesis status stream: " 
PARTITION_KEY_TO_BE_SENT_TO_KINESIS_STATUS_STREAM = "Partition Key to be sent to kinesis status stream: "
TOTALPAGES_PDFPAGES_NOT_AVAILLABLE_IN_REQUEST_BODY = "totalPages/pdfPages not availlable in request body"
GETTING_PDF_PAGES_FROM_DB = "Getting pdfPages from DB."
PDF_PAGES_GOT_FROM_DB = "pdfPages got from DB: "
TOTALPAGES_PDFPAGES_IS_AVAILLABLE_IN_REQUEST_BODY = "totalPages/pdfPages is availlable in request body"
TOTALPAGES_PDFPAGES_GOT_FROM_REQUEST_BODY = "totalPages/pdfPages got from request body: " 
NO_VALID_TOTALPAGES_PDFPAGES_IN_REQUEST_BODY_OR_DB = "No valid totalPages/pdfPages in request body or DB."
NONE = 'None'
# view and model
PDF_PAGES = "pdfPages"

MONGO_UPDATED = "updatedExisting"
# mock
PAGE_CONTENT_CODES = """<dosboundary id='1040'>  <dos>01/01/1900</dos>    CCommunity HEALTH CARE
<ignore><patname>John Doe</patname>
70 Y old Male, DOB: 01/01/1900
Account Number: 3481</ignore>
123 FAKEADDRESS, FAKECITY, ST-
9759
Home: <dos>01/01/1900</dos>
Guarantor:FAKELASTNAME, FIRSTNAME Insurance: SummaCare
Medicare
Appointment Facility: Community Health Care Inc
08/11/2017 Progress Notes: Rodney K. Ison, MD
Reason for Appointment
1. Diabetes check- fasting
2. refill:Actoplus, Lisinopril
3. MAWV with Jordan afterwards
4. PP call done. pt to bring med bottles and refills then- need vitals for RKI /tkb
5. States that something bit him a few weeks back and has red bumps on lower left leg
6. KP
History of Present Illness
Health Report Card:
Smoking
Status: Former:
Diabetic Education
Date completed: 
<patname>Doe, John</patname>
HbA1c
<procred>Dr. Jane Doe, MD</procred>Date last done: 03/10/2017 >
Result: 8.3
Microalbumin
Date last done: 03/10/2017 >
Result: negative
Retinal Exam
Date of Last Eye Exam including retinal and glaucoma check: 01/09/2017 >
Results: Diabetic Retinopathy absent
Self Blood Glucose testing last done
Date >
Foot Exam
Date last done: 03/10/2017 nl.
LDL Goal:
Personal goal is Less than 100
HDL Goal:
Personal Goal is Greater than 50
General:
<code icd='TESTICD1' hcc='TESTHCC1' confidence='100'> Hypertension </code> c/o Need for wellness examination Medicare Annual Wellness Visit.
Concern about family history of diabetes.
Also discussed review of medical history, review of specialists and suppliers regularly involved in the patient's
medical care.
Smart Form Data Elements:<code icd='TESTICD2' hcc='TESTHCC2' rxhcc='TESTRXHCC2' confidence='100'> Flu </code>polyneuropathy
Did you have a drink in the last year? Yes
How often did you have a drink c<code icd='1' hcc='2' rxhcc='3' confidence='100'> 45 </code>ontaining alcohol in the last year? Monthly or less (1 point)
How many drinks did you have on a typical day in the last year? 1 or 2 (0 points)
How often did you have six or more drinks on one occasion during the last year? Never (0 points)
Points: 1
Patient:FAKELASTNAME, FIRSTNAME <dob>DOB: 01/01/1900</dob> Progress Note: Rodney K. Ison, MD 08/11/2017
Note generated by eClinicalWorks EMR<dob>DOB2: 01/01/1900</dob>/PM Software (www.eclinicalworks.com)
Page 1 of 7
</dosboundary>"""


PAGE_CONTENT_DATES = """<dos>01/01/1900</dos>      DCommunity HEALTH CARE
<ignore><patname>John Doe</patname>
70 Y old Male, DOB: 01/01/1900
Account Number: 3481</ignore>
123 FAKEADDRESS, FAKECITY, ST-
9759
Home: <dos>01/01/1900</dos>
Guarantor:FAKELASTNAME, FIRSTNAME Insurance: SummaCare
Medicare
Appointment Facility: Community Health Care Inc
08/11/2017 Progress Notes: Rodney K. Ison, MD
Reason for Appointment
1. Diabetes check- fasting
2. refill:Actoplus, Lisinopril
3. MAWV with Jordan afterwards
4. PP call done. pt to bring med bottles and refills then- need vitals for RKI /tkb
5. States that something bit him a few weeks <date_time>01/01/1901</date_time>back and has red bumps on lower left leg
6. KP
History of Present Illness
Health Report Card:
Smoking
Status: Former:
Diabetic Education
Date completed: 
<patname>Doe, John</patname>
HbA1c
<procred>Dr. Jane Doe, MD</procred>Date last done: 03/10/2017 >
Result: 8.3
Microalbumin
Date last done: 03/10/2017 >
Result: negative
Retinal Exam
Date of Last Eye Exam including retinal and glaucoma check: 01/09/2017 >
Results: Diabetic Retinopathy absent
Self Blood Glucose testing last done
Date >
Foot Exam
Date last done: 03/10/2017 nl.
LDL Goal:
Personal goal is Less than 100
HDL Goal:
Personal Goal is Greater than 50
General: c/o Need for wellness examination Medicare Annual Wellness Visit.
Concern about family history of diabetes.
Also discussed review of medical history, review of specialists and suppliers regularly involved in the patient's
medical care.
Smart Form Data Elements:polyneuropathy
Did you have a drink in the last year? Yes
How often did you have a drink containing alcohol in the last year? Monthly or less (1 point)
How many drinks did you have on a typical day in the last year? 1 or 2 (0 points)
How often did you have six or more drinks on one occasion during the last year? Never (0 points)
Points: 1
Patient:FAKELASTNAME, FIRSTNAME <dob>DOB: 01/01/1900</dob> Progress Note: Rodney K. Ison, MD 08/11/2017
Note generated by eClinicalWorks EMR<dob>DOB2: 01/01/1900</dob>/PM Software (www.eclinicalworks.com)
Page 1 of 7
"""

ENCOUNTER_START_PAGE_ID = 'positions.startPageId'
ENCOUNTER_END_PAGE_ID = 'positions.endPageId'
ERROR_LOGGER_MESSAGE_POSITIONS_LIST = "pages list not updated against the " \
                                   "patient id"
NLP_CONFIGURATION_SERVICE_NAME = 'NLP'
LOCAL_METADATA_KEY = 'localMetadataID'
LOCAL_METADATA_ATTRIBUTE_NOT_FOUND = {'message':
                                      'local metadata attribute not found in '
                                      'patient entry'}
