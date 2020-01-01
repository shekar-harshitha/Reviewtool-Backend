"""
This model is for ICD related APIs
"""
from bson import ObjectId

from manage import microservice_db
import constants as microservice_constants
import icd.constants as app_constants
from logger import ICDLogger as logger


def add_icd_code(encounter_object_id, icd_object):
    """
    This methods interacts with the database and adds the icd code object
    against the given encounter_id
    :param encounter_object_id:
    :param icd_object: dict contains the request data
    :return: bool for success or failure
    """
    try:
        response = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION].update(
                {
                    microservice_constants.MONGO_ID: encounter_object_id
                },
                {
                    microservice_constants.ADD_TO_SET:
                        {
                            app_constants.ICDS: icd_object
                        }
                }
            )
        if response[microservice_constants.MONGO_UPDATED]:
            return microservice_constants.ONE
        return microservice_constants.TWO
    except Exception as identifier:
        logger.error(str(identifier))
        return microservice_constants.ZERO


def icd_id_exists(encounter_object_id, icd_code_object_id):
    """
    This method interacts with the database to check if the icd code object
    exists in the specified encounter object
    :param encounter_object_id: object_id of encounter
    :param icd_code_object_id: object_id of icd
    :return:
    """
    try:
        icd_code = microservice_db[microservice_constants.ENCOUNTER_COLLECTION].find_one(
            {
                microservice_constants.MONGO_ID: encounter_object_id,
                f"{app_constants.ICDS}.{microservice_constants.MONGO_ID}": icd_code_object_id
            }
        )
        return icd_code
    except Exception as identifier:
        logger.error(str(identifier))

    return False


def encounter_id_exists(object_id):
    """
    This method interacts with the database to verify if the object exists
    for the object_id in the collection
    :param object_id: object_id of encounter
    :return: bool
    """
    try:
        encounters_count = microservice_db[microservice_constants.ENCOUNTER_COLLECTION].find(
            {
                microservice_constants.MONGO_ID: object_id
            }
        ).count()
        if encounters_count:
            return True
    except Exception as identifier:
        logger.error(str(identifier))

    return False


def get_icd_codes(object_id):
    """
    This method interacts with the database and retrieves the ICD codes for
    the given encounter_id.
    That icd dict must not have deleted true in it and
    the statusId that it is related to must also not be Rejected
    :param object_id: ObjectId for encounter
    :return: list of ICD code objects
    """
    icd_codes_list = list()
    try:
        encounter_collection_cursor = microservice_db[
            microservice_constants.ENCOUNTER_COLLECTION].find_one(
                {
                    microservice_constants.MONGO_ID: object_id
                },
                {
                    microservice_constants.MONGO_ID: 0,
                    app_constants.ICDS: 1
                }
            )

        for item in encounter_collection_cursor[app_constants.ICDS]:
            item[microservice_constants.ICD_ID] = str(item[microservice_constants.MONGO_ID])

            # delete the _id from dict because its not JSON serializable
            if item[microservice_constants.MONGO_ID]:
                del item[microservice_constants.MONGO_ID]

            # if deleted key is in the dict, make sure its value is not true
            if microservice_constants.DELETED in item:
                # if deleted is true: continue to next iteration because
                # its not required in icds list
                if item[microservice_constants.DELETED]:
                    continue
                # if its value is false: remove the deleted key from icds list
                del item[microservice_constants.DELETED]
            # if status key is in the dict:
            # make sure its value in workflow collection is not Rejected
            if item.get(microservice_constants.STATUS):
                stages_collection_cursor = microservice_db[
                    microservice_constants.STAGES_COLLECTION].find_one(
                        {
                            microservice_constants.MONGO_ID:
                                ObjectId(item[microservice_constants.STATUS]),
                            microservice_constants.LABEL:
                                microservice_constants.REJECTED
                        }
                    )
                # if status is Rejected: continue to next iteration
                # because its not required in icds list
                if stages_collection_cursor:
                    continue

                # if its value is not Rejected: remove the status key from icds list
                del item[microservice_constants.STATUS]

            # append the current dict to icds list which would be used in response
            icd_codes_list.append(item)

    except Exception as identifier:
        logger.error(str(identifier))

    return icd_codes_list


def soft_delete_icd_code(encounter_object_id, icd_code_object_id):
    """
    This method interacts with the database and deletes the icd code object
    for the icd_code_object_id in the encounter object specified by the
    encounter_object_id
    :param encounter_object_id: ObjectId of encounter
    :param icd_code_object_id: ObjectId of icd
    :return: bool for success or failure
    """
    try:
        microservice_db[microservice_constants.ENCOUNTER_COLLECTION].update(
            {
                microservice_constants.MONGO_ID: encounter_object_id,
                f"{app_constants.ICDS}.{microservice_constants.MONGO_ID}": icd_code_object_id
            },
            {
                microservice_constants.SET: {
                    f"{app_constants.ICDS}."
                    f"{microservice_constants.POSITIONAL_OPERATOR}."
                    f"{microservice_constants.DELETED}": True
                }
            }
        )
    except Exception as identifier:
        logger.error(str(identifier))
        return False
    return True


def update_icd_code(encounter_object_id, icd_code_object_id, payload):
    """
    This method interacts with the database and update the icd code object
    for the icd_code_object_id in the encounter object specified by the
    encounter_object_id
    :param encounter_object_id: ObjectId of encounter
    :param icd_code_object_id: ObjectId of icd
    :param payload:
    :return: bool for success or failure
    """
    try:
        update_query_find = {
            microservice_constants.MONGO_ID: encounter_object_id,
            f"{app_constants.ICDS}.{microservice_constants.MONGO_ID}":
                icd_code_object_id
        }

        update_query_replace = {
            microservice_constants.SET: {
                f"{app_constants.ICDS}."
                f"{microservice_constants.POSITIONAL_OPERATOR}."
                f"{app_constants.ICD}": payload[app_constants.ICD],
                f"{app_constants.ICDS}."
                f"{microservice_constants.POSITIONAL_OPERATOR}."
                f"{app_constants.CONFIDENCE}": payload[app_constants.CONFIDENCE]
            }
        }

        if app_constants.HCC in payload:
            update_query_replace[microservice_constants.SET].update({
                f"{app_constants.ICDS}."
                f"{microservice_constants.POSITIONAL_OPERATOR}."
                f"{app_constants.HCC}": payload[app_constants.HCC]
            })

        if app_constants.RXHCC in payload:
            update_query_replace[microservice_constants.SET].update({
                f"{app_constants.ICDS}."
                f"{microservice_constants.POSITIONAL_OPERATOR}."
                f"{app_constants.RXHCC}": payload[app_constants.RXHCC]
            })
        microservice_db[microservice_constants.ENCOUNTER_COLLECTION].update_one(
            update_query_find,
            update_query_replace
        )

    except Exception as identifier:
        logger.error(str(identifier))
        return False
    return True


# UPDATE ICD CODE STATUS
def update_icd_code_status_model(query, values):
    """
    This function updates the comment with reference to particular patientID
    :param key_arg: query to match, values to update
    :return: updateResult object
    """

    try:
        updateResult = microservice_db[microservice_constants.ENCOUNTER_COLLECTION].update_one(
            query, values)

        return updateResult
    except Exception:
        logger.exception(
            f"Exception occurred while updating icd code status against encounter and icd id"
        )
        return None


#GET HCC AND RXHCC AGAINST AN ICD CODE AND DOS
def get_hcc_and_rxhcc_model(query, projection):
    """
    This function gets the hcc and rxhcc with reference to particular icd code and dos.
    :param: query to filter
    :return: Found object with required attributes
    """

    try:
        result = microservice_db[microservice_constants.ICD_MAPPING_COLLECTION].find_one(
            query, projection)

        return result
    except Exception:
        logger.exception(
            f"Exception occurred while getting the hcc and rxhcc with reference to particular icd code and dos."
        )
        return None


#STANDARD FUNCTION
def is_entry_exist(query, collection_name):
    """
    This will check if collection entry exist against the given object id or not
    :param collection_name: collection to check
    :param query: query to check
    :return: object
    """
    try:
        collection_entry = microservice_db[collection_name].find_one(query)
        return collection_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return None
