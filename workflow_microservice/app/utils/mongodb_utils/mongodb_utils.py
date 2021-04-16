from bson import ObjectId
from bson.errors import InvalidId
from marshmallow import ValidationError

from app.utils.mongodb_utils import mongodb_utils_logger
from constants import MEDICAL_RECORD_ID, PREVIOUS_MEDICAL_RECORD_ID
from manage import microservice_db


def invalidate_collection_data_by_medical_record_id(
        collection: str,
        medical_record_id: str,
        additional_filter: dict = {},
) -> int:
    """Invalidate collection data by medical record id
        renames medical_record_id as previous_medical_record_id
        and sets medical_record_id to null

    Args:
        collection: the collection we will invalidate data from
        medical_record_id: MedicalRecord for collection data
        additional_filter: additional filter to invalidate records

    Returns:
        affected doc ids
    """
    try:
        medical_record_id = ObjectId(medical_record_id)
    except InvalidId:
        raise ValidationError(f"{medical_record_id} is not a valid MedicalRecord Id.")

    try:
        _filter_rename = {MEDICAL_RECORD_ID: medical_record_id, **additional_filter}
        _filter_set = {PREVIOUS_MEDICAL_RECORD_ID: medical_record_id, **additional_filter}
        _update_rename = {'$rename': {MEDICAL_RECORD_ID: PREVIOUS_MEDICAL_RECORD_ID}}
        _update_set = {'$set': {MEDICAL_RECORD_ID: None}}
        microservice_db[collection].update_many(filter=_filter_rename, update=_update_rename)
        updated_pages = microservice_db[collection].update_many(filter=_filter_set, update=_update_set)
        return updated_pages.modified_count
    except Exception as error:
        mongodb_utils_logger.exception(error)
        raise Exception(error)