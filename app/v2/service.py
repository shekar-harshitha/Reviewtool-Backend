# -*- coding: utf-8 -*-
"""v2.service.py

This module contains shared service logic for the v2 models.

TODO: 23209 clean up exception handling
"""
from dataclasses import dataclass


@dataclass
class LabelLocation:
    """Encounter Label Location Object"""
    page_id: str
    start_idx: int
    end_idx: int
