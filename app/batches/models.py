from flask import jsonify
from manage import microservice_db
from bson.objectid import ObjectId
import batches.constants as const
import constants as constants
from typing import Dict


def get_batches() -> list:
    try:
        pipeline = [
            {const.LOOKUP:
            {
                'from': constants.PATIENT_COLLECTION,
                const.LOCAL_FIELD: const.PATIENTS + "." + const.PATIENT_OBJECT_ID,
                const.FOREIGN_FIELD: const.MONGO_ID,
                'as': const.CHARTS
            }},
            {const.ADDFIELDS: {
                const.TOTAL_CHARTS: {const.SIZE: "$" + const.CHARTS},
                const.TOTAL_PAGES: {const.SUM: "$" + const.CHARTS + "." + const.PDFPAGES}, 
            }},
            {const.PROJECT: {
                const.MONGO_ID: 1,
                const.BATCH_NAME: "$" + const.BATCH_ID,
                const.RECEIVED: "$" + const.CREATED_DATE,
                const.TOTAL_CHARTS: "$" + const.TOTAL_CHARTS,
                const.TOTAL_PAGES: "$" + const.TOTAL_PAGES,
                const.PRIORITY: {
                                    const.IFNULL: ["$" + const.PRIORITY, "-"]
                                }
            }}
        ]
        batches = list(microservice_db[constants.BATCHES_COLLECTION].aggregate(pipeline))
        return batches
    except AttributeError as identifier:
        raise identifier("ATTRIBUTE_ERROR")
    

def get_batch(obid) -> (Dict[str, str] or None):
    """
    :param key_arg:
    Takes an input key value pair and search the batches database against that kay value pair and returns the record.
    :return:
    """
    try:
        pipeline = [
            {const.MATCH: 
                {const.MONGO_ID: obid}
            },
            {const.LOOKUP:
                {
                    'from': constants.PATIENT_COLLECTION,
                    const.LOCAL_FIELD: const.PATIENTS + "." + const.PATIENT_OBJECT_ID,
                    const.FOREIGN_FIELD: const.MONGO_ID,
                    'as': const.CHARTS
                }
            },
            {const.ADDFIELDS: 
                {
                    const.TOTAL_CHARTS: {const.SIZE: "$" + const.CHARTS},
                    const.TOTAL_PAGES: {const.SUM: "$" + const.CHARTS + "." + const.PDFPAGES}, 
                }
            },
            {const.PROJECT: 
                {
                    const.MONGO_ID: 1,
                    const.BATCH_NAME: "$" + const.BATCH_ID,
                    const.RECEIVED: "$" + const.CREATED_DATE,
                    const.TOTAL_CHARTS: "$" + const.TOTAL_CHARTS,
                    const.TOTAL_PAGES: "$" + const.TOTAL_PAGES,
                    const.PRIORITY: {
                                        const.IFNULL: ["$" + const.PRIORITY, "-"]
                                    }
                }
            }
        ]
        batches = list(microservice_db[constants.BATCHES_COLLECTION].aggregate(pipeline))
        return batches
    except AttributeError as identifier:
        raise identifier("ATTRIBUTE_ERROR")

def update_batch(update_set_raw):
    """
    :param batch_id:
    :param key:
    :param value:
    Takes the batch id, info to update the batch's key into that value and update it in database.
    :return:
    """
    for i in range(len(update_set_raw)):
        try:
            batch_object_id = ObjectId(update_set_raw[i][const.MONGO_ID])
            batch = microservice_db[constants.BATCHES_COLLECTION].find({const.MONGO_ID: batch_object_id})
        except Exception as e:
            return ValueError(const.BATCH_ID_NOT_FOUND)

    for i in range(len(update_set_raw)):
        batch_object_id = ObjectId(update_set_raw[i][const.MONGO_ID])
        update_set = dict([(k, update_set_raw[i][k]) for k in const.EDIT_BATCH_WHITELIST if k in update_set_raw[i]])
        if not update_set:
            return ValueError(const.NO_REQUIRED_FIELD)
        else:
            microservice_db[constants.BATCHES_COLLECTION].update_one(
                {const.MONGO_ID: ObjectId(batch_object_id)},
                {constants.SET: update_set}
            ).matched_count
    return len(update_set_raw)