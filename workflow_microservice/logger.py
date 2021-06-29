from manage import app
from bson import json_util


class BaseLogger:
    """base application logger"""
    def __init__(self, module):
        self.message_prefix = f'Workflow - {module}'

    def parse_details(self, details):
        details_str = ''
        if details:
            try:
                details_str = f'\nDetails:\n{json_util.dumps(details, indent=4, sort_keys=True)}'
            except Exception:
                pass
        return details_str

    def info(self, msg, details: dict = None):
        app.logger.info(f"{self.message_prefix} - {msg}{self.parse_details(details)}")

    def warning(self, msg, details: dict = None):
        app.logger.warning(f"{self.message_prefix} - {msg}{self.parse_details(details)}")

    def error(self, msg, details: dict = None, exc_info: bool = False):
        app.logger.error(f"{self.message_prefix} - {msg}{self.parse_details(details)}", exc_info=exc_info)

    def exception(self, msg, details: dict = None, exc_info: bool = True):
        app.logger.exception(f"{self.message_prefix} - {msg}{self.parse_details(details)}", exc_info=exc_info)

    def critical(self, msg, details: dict = None, exc_info: bool = True):
        app.logger.critical(f"{self.message_prefix} - {msg}{self.parse_details(details)}", exc_info=exc_info)
