from bson.objectid import ObjectId
from bson.errors import InvalidId
from marshmallow import ValidationError
from manage import microservice_db
from save_page.constants import *
import encounter.constants as encounter_constants
import constants as const


def is_patient(key_arg):
    """
    This will check if patient exist against the patient_id or not
    :param key_arg: key value pair for patient's object id
    :return: bool
    """
    try:
        patient_entry = \
            microservice_db[const.PATIENT_COLLECTION].find_one(
                key_arg)
        return patient_entry
    except Exception as identifier:
        return False


def add_page_data(data):
    """
    This function adds a page entry in page collection.

    Arguments:
        data -- file name of patient,
                year when the file was uploaded,
                s3 path for file
    Return:
        objectID -- page ID for the added entry
    """
    try:
        page_data = microservice_db[const.PAGE_COLLECTION].insert_one(data)
        return page_data.inserted_id
    except Exception as e:
        return None


def get_current_page_id(pipeline: list) -> list or None:
    """
    Run a pipeline on the patient collection.
    Args:
        pipeline: data base mongo pipeline

    Returns:
        list of patients

    """
    try:
        current_page_id = microservice_db[const.PATIENT_COLLECTION].aggregate(pipeline)
        return list(current_page_id)
    except Exception:
        return None


def update_page_id(patient_object_id, current_page_id, new_page_id, time_stamp):
    """
    This will update the current page id to new page id in recordContent and
    add a new entry to edit history in patient collection
    :param patient_object_id: the object id of patient object in
            Patient Collection
    :param current_page_id: the current pageId in recordContent in
            Patient Collection
    :param new_page_id: the object id of the new page added into the Page
    collection
    :param time_stamp : timestamp value sent by frontend
    :return: bool
    """

    try:
        update_current_id = microservice_db[const.PATIENT_COLLECTION].update(
            {
                PATIENT_OBJECT_ID_KEY: patient_object_id,
                RECORD_CONTENT_PAGE_ID_KEY: current_page_id
            },
            {UPDATE_SET: {RECORD_CONTENT_PAGE_ID_FIELD: new_page_id}})
    except Exception as e:
        return False

    try:
        add_to_edit_history = \
            microservice_db[const.PATIENT_COLLECTION].update(
                {
                    PATIENT_OBJECT_ID_KEY: patient_object_id,
                    RECORD_CONTENT_PAGE_ID_KEY: new_page_id},
                {UPDATE_ADD_TO_SET: {
                    RECORD_CONTENT_EDIT_HISTORY_FIELD: {
                        SERVICE_KEY: SERVICE_REVIEW_TOOL,
                        VALUE_KEY: current_page_id,
                        TIME_STAMP: time_stamp}}})
    except Exception as e:
        return False
    return True


def get_max_page_number(page_object_id) -> int:
    """
    Takes page_object_id and returns the max page number.

    :param page_object_id: Object ID of Page collection document.
    :type page_object_id: ObjectId
    :return: Returns the max page number.
    :rtype: int
    """

    try:
        record_content = microservice_db[const.PATIENT_COLLECTION] \
            .find_one(
            {
                const.RECORD_CONTENT_PAGE_ID_KEY: page_object_id
            },
            {
                const.MONGO_ID: 0,
                const.RECORD_CONTENT_PAGE_ID_FIELD: 1,
            }
        )

        if record_content is None:
            return 0
        else:
            return int(record_content[PATIENT_RECORD_LIST][0]
                       [encounter_constants.PAGE_NUMBER])
    except Exception as e:
        return 0


def is_valid_page_id(page_id: str, raise_exception: bool = False) -> bool:
    """Validate Page id exist.

    Args:
        page_id: data base id
        raise_exception: Defaults to None.
            If True will raise a ValidationError.

    Returns:
        True if the id is found. False if the id is NOT found.

    Raises:
        ValidationError({page_id} is not a valid MedicalRecord id.)
    """
    try:
        page_object_id = ObjectId(page_id)
    except InvalidId:
        raise ValidationError(f"{page_id} is not a valid Object id.")

    is_valid = microservice_db[const.PAGE_COLLECTION].find(
        {const.MONGO_ID: page_object_id},
        {const.MONGO_ID: 1}
    )
    if is_valid.count():
        return True

    if raise_exception:
        raise ValidationError(f"{page_id} is not a valid page id.")

    return False


def is_page_linked_to_medical_record(page_id: str, medical_record_id: str) -> bool:
    """Validate page and medical record are linked.

    Args:
        page_id: data base id for page
        medical_record_id: data base id for page

    Returns:
        bool - True if records are linked, False otherwise.

    """
    try:
        page_object_id = ObjectId(page_id)
    except InvalidId:
        raise ValidationError(f"{page_id} is not a valid Object id.")

    try:
        medical_record_object_id = ObjectId(medical_record_id)
    except InvalidId:
        raise ValidationError(f"{medical_record_id} is not a valid Object id.")

    is_valid = microservice_db[const.PAGE_COLLECTION].find(
        {
            const.MONGO_ID: page_object_id,
            const.PATIENT_ID: medical_record_object_id
        },
        {const.MONGO_ID: 1}
    )

    if is_valid.count():
        return True

    return False
