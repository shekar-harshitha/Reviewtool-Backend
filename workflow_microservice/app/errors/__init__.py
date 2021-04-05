# -*- coding: utf-8 -*-
"""app.errors

Initialize error classes for application wide usage.
"""


class EntityNotFound(Exception):
    """Entity Not found 404 error"""
    msg = 'EntityNotFound'

    def __init__(self, msg):
        self.msg = f'EntityNotFound - {msg}'
