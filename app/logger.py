from manage import app


class BaseLogger:
    """base application logger"""
    def __init__(self, message_prefix):
        self.message_prefix = message_prefix

    def info(self, msg):
        app.logger.info(f"{self.message_prefix} - {msg}")

    def warning(self, msg):
        app.logger.warning(f"{self.message_prefix} - {msg}")

    def error(self, msg):
        app.logger.error(f"{self.message_prefix} - {msg}")

    def exception(self, msg):
        app.logger.exception(f"{self.message_prefix} - {msg}")


class AuthenticationLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - Authentication - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - Authentication - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - Authentication - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - Authentication - {msg}")


class LoginConfigurationsLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - LoginConfigurations - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - LoginConfigurations - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - LoginConfigurations - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - LoginConfigurations - {msg}")


class ConfigurationsLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - Configurations - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - Configurations - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - Configurations - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - Configurations - {msg}")


class GlobalMetadataLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - GlobalMetadata - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - GlobalMetadata - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - GlobalMetadata - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - GlobalMetadata - {msg}")


class PatientLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - Patient - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - Patient - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - Patient - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - Patient - {msg}")


class LocalMetadataLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - LocalMetadata - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - LocalMetadata - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - LocalMetadata - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - LocalMetadata - {msg}")


class WorkflowManagementViewLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - Management - View - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - Management - View - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - Management - View - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - Management - View - {msg}")


class OCRLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - OCR - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - OCR - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - OCR - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - OCR - {msg}")


class SavePageLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - SavePage - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - SavePage - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - SavePage - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - SavePage - {msg}")


class CustomerLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - Customer - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - Customer - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - Customer - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - Customer - {msg}")


class EncounterLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - Encounter - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - Encounter - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - Encounter - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - Encounter - {msg}")


class WorkflowLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - state-workflow - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - state-workflow - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - state-workflow - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - state-workflow - {msg}")


class ICDLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - ICD - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - ICD - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - ICD - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - ICD - {msg}")


class XmlParserLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - NLP/Parser - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - NLP/Parser - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - NLP/Parser - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - NLP/Parser - {msg}")


class NLPLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - NLP - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - NLP - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - NLP - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - NLP - {msg}")


class KinesisProducerLogger:
    @classmethod
    def info(cls, msg):
        app.logger.info(f"Workflow - Kinesis Producer - {msg}")

    @classmethod
    def warning(cls, msg):
        app.logger.warning(f"Workflow - Kinesis Producer - {msg}")

    @classmethod
    def error(cls, msg):
        app.logger.error(f"Workflow - Kinesis Producer - {msg}")

    @classmethod
    def exception(cls, msg):
        app.logger.exception(f"Workflow - Kinesis Producer - {msg}")
