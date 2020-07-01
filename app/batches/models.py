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
                                },
                const.TYPE: {
                                const.IFNULL: ["$" + const.TYPE, "-"]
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
                                    },
                    const.TYPE: {
                                    const.IFNULL: ["$" + const.TYPE, "-"]
                                }
                }
            }
        ]
        batches = list(microservice_db[constants.BATCHES_COLLECTION].aggregate(pipeline))
        return batches
    except AttributeError as identifier:
        raise identifier("ATTRIBUTE_ERROR")

