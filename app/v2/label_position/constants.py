# -*- coding: utf-8 -*-
"""v2.label_position.constants.py

This module contains contents for the encounter label package.
"""

# API layer constants
LABEL_POSITION_V2 = 'label_position_v2'
# model layer constants
LABEL_POSITIONS_COLLECTION = "label_position"
ENCOUNTER_COLLECTION = "encounters"
# Response Envelopes
LABEL_POSITIONS = "label_positions"

# label position attribute values and keys constants
# keys
VALUE = "value"
PAGE_NUMBER = "page_number"
MEDICAL_RECORD_ID = "medical_record_id"
ENCOUNTER_ID = "encounter_id"
LABEL_ID = "label_id"
PAGE_ID = "page_id"
IS_VALID = 'is_valid'
SERVICE = 'service'
BOUNDARY = 'boundary'
DELETED = 'deleted'
# values
NOT_FOUND = "" # for PAGE_NUMBER
VALID = 'yes' # for IS_VALID
INVALID = 'no' # for IS_VALID
ICD_SERVICE = 'icd' # for SERVICE
VR_SERVICE = 'vr' # for SERVICE
BOUNDARY_START = 'start_page' # for BOUNDARY
BOUNDARY_END = 'end_page' # for BOUNDARY



