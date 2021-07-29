# -*- coding: utf-8 -*-
"""app.icd_model_mapping.aws_constants.py

This module contains contents for the ICD Model Mapping package.
"""

# API layer constants
from typing import Final

MODEL_MAPPING_V2 = 'model_mapping_v2'


# Response Envelopes
ICD_CODES = "icd_codes"

# model layer constants
MODEL_MAPPING_COLLECTION = "modelMapping"
ICD_CODE = "icd_code"
YEAR = "year"
DESCRIPTION = "description"
PLAN = "plan"

class plans:
    COMMERCIAL: Final = "Commercial"
    MEDICARE: Final = "MA"
