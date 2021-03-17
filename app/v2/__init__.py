# -*- coding: utf-8 -*-
"""v2.attestation

Initialize logger for the v2 module.
"""
from logger import BaseLogger

v2_logger = BaseLogger("Workflow - V2")

def passthrough(*args):
    if len(args) == 1:
        return args[0]
    else:
        return args
