from manage import microservice_db
from bson.objectid import ObjectId
import batches.constants as const
import constants as constants
from typing import Dict


def get_batches() -> list:
    """
    Get all the batches from the batch collection.
    Returns: [BatchDAO]
    """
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
                const.BATCH_NAME: "$" + const.BATCHID,
                const.RECEIVED: "$" + const.CREATED_DATE,
                const.TOTAL_CHARTS: "$" + const.TOTAL_CHARTS,
                const.TOTAL_PAGES: "$" + const.TOTAL_PAGES,
                const.PRIORITY: {
                                    const.IFNULL: ["$" + const.PRIORITY, "-"]
                                },
                const.TYPE: {
                                const.IFNULL: ["$" + const.TYPE, "-"]
                            },
                const.STATUS: {
                    const.IFNULL: ["$" + const.STATUS, "-"]
                }
            }}
        ]
        batches = list(microservice_db[constants.BATCHES_COLLECTION].aggregate(pipeline))
        return batches
    except AttributeError as identifier:
        raise identifier("ATTRIBUTE_ERROR")
    

def get_batch(batch_id: ObjectId) -> (Dict[str, str] or None):
    """
    Query the batch collection and get a batch by batch id.
    Args:
        batch_id: ObjectId
    Returns: [BatchDAO] or None
    """
    pipeline = [
        {const.MATCH:
            {const.MONGO_ID: batch_id}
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
                const.BATCH_NAME: "$" + const.BATCHID,
                const.RECEIVED: "$" + const.CREATED_DATE,
                const.TOTAL_CHARTS: "$" + const.TOTAL_CHARTS,
                const.TOTAL_PAGES: "$" + const.TOTAL_PAGES,
                const.PRIORITY: {
                                    const.IFNULL: ["$" + const.PRIORITY, "-"]
                                },
                const.TYPE: {
                                const.IFNULL: ["$" + const.TYPE, "-"]
                            },
                const.STATUS: {
                                const.IFNULL: ["$" + const.STATUS, "-"]
                                }
            }
        }
    ]
    batches = list(microservice_db[constants.BATCHES_COLLECTION].aggregate(pipeline))
    return batches


def update_batch(update_set_raw: list) -> int:
    """
    Update multiple batches by _id in the batch collection.
    editable fields ['type', 'priority']
    Args:
        update_set_raw: List of editBatchRequest

    Returns: number of updated batches.
    """
    update_rs = 0
    editable_fields = ['type', 'priority']
    update_set = dict([(field, {}) for field in editable_fields])
    # group batch_id by editable_fields
    for item in update_set_raw:
        if item.get(const.BATCH_ID) is None:
            continue
        for key in editable_fields:
            if item.get(key):
                update_set[key].setdefault(item[key], []).append(ObjectId(item[const.BATCH_ID]))
    # update each set per group
    for field, group in update_set.items():
        if bool(group):
            for val, id_list in group.items():
                update_rs += microservice_db[constants.BATCHES_COLLECTION].update_many(
                            {const.MONGO_ID: {const.IN: id_list}},
                            {constants.SET: {field:val}}
                        ).matched_count
    
    return update_rs
