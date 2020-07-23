"""
This model is for mapping related APIs
"""
import xlrd

from bson import ObjectId
import os
from manage import microservice_db
import constants as microservice_constants
import mapping.constants as app_constants
from logger import ICDLogger as logger


def get_mapping_id(model, year):
    """
    This methods interacts with the database and gets mapping_id
    :param year: value for year of mapping_id
    :param model: value for model of mapping_id
    :return: mapping_id
    """
    mapping_id = ""
    try:
        model_mapping_cursor = microservice_db[
            microservice_constants.MODEL_MAPPING_COLLECTION].find_one(
            {
                app_constants.MODEL: model,
                app_constants.YEAR: year,
                app_constants.ACTIVE: app_constants.TRUE
            },
            {
                microservice_constants.MONGO_ID: 1,
            }
        )
        mapping_id = model_mapping_cursor[microservice_constants.MONGO_ID]
    except Exception as identifier:
        logger.error(str(identifier))
    return mapping_id


def mapping_id_exists(object_id):
    """
    This method interacts with the database to verify if the object exists
    for the object_id in the collection
    :param object_id: object_id of mapping
    :return: bool
    """
    try:
        mappings_count = microservice_db[microservice_constants.MODEL_MAPPING_COLLECTION].find(
            {
                microservice_constants.MONGO_ID: object_id
            }
        ).count()
        if mappings_count:
            return True
    except Exception as identifier:
        logger.error(str(identifier))

    return False


def get_mapping_by_id(object_id):
    """
    This method interacts with the database and retrieves the ICD codes for
    the given encounter_id.
    That icd dict must not have deleted true in it and
    the statusId that it is related to must also not be Rejected
    :param object_id: ObjectId for modelMapping
    :return: list of ICD code objects
    """
    try:
        model_mapping_cursor = microservice_db[
            microservice_constants.MODEL_MAPPING_COLLECTION].find_one(
            {
                microservice_constants.MONGO_ID: object_id
            }
        )

    except Exception as identifier:
        logger.error(str(identifier))

    return model_mapping_cursor


def sheet_to_json_collection(filepath):
    """
    This method takes a xlsx file and turns each row into a JSON object with column header as key
    and row val as value
    :param filepath: ObjectId for modelMapping
    :return: array of json objects for each row in sheet
    """
    json_col = []
    # opens the xlsx workbook
    try:
        wb = xlrd.open_workbook(filepath)
    except Exception as e:
        print(e)
        exit(1)

    sheet = wb.sheet_by_index(0)
    headings = []
    row = sheet.row_slice(app_constants.HEADING_ROW)
    for j in range(0, sheet.ncols):
        headings.append(row[j].value.replace('\n', ' '))
        j += 1

    # iterates over all the rows in the sheet
    for i in range(app_constants.DATA_ROW_START, sheet.nrows):
        row = sheet.row_slice(i)

        if sheet.row_slice(i)[0].value == '':
            break

        icd_object = {}
        for j in range(0, sheet.ncols):
            icd_object[headings[j]] = row[j].value
        json_col.append(icd_object)

    os.remove(filepath)
    return json_col


def array_to_json_collection(rows):
    """
    This method takes list of row into a JSON object with first row as header
    and row val as value
    :param rows: list of row
    :return: array of json objects for each row in sheet
    """

    header = [col.replace('\n', ' ') for col in rows[0]]

    # iterates over all the rows in the sheet
    json_col = [dict(zip(header, row)) for row in rows[1:] if row[0]]

    return json_col


def add_mapping_entry(data):
    """
    This function adds a mapping entry to modelMapping

    Arguments:
        data -- model_type, year, valid_from, valid_to, ICDs, active
    Return:
        objectID -- patient ID for the added entry
    """
    # check for exisiting enries with model_type and year matching. turn active to false

    try:
        model = data[app_constants.MODEL]
        year = data[app_constants.YEAR]
        microservice_db[
            microservice_constants.MODEL_MAPPING_COLLECTION].find_one_and_update(
            {
                app_constants.MODEL: model,
                app_constants.YEAR: year,
                app_constants.ACTIVE: app_constants.TRUE
            },
            {
                microservice_constants.SET: {
                    app_constants.ACTIVE: app_constants.FALSE
                }
            }
        )
    except Exception as identifier:
        logger.error(str(identifier))

    # Proceeed with insert
    try:
        mapping_data = microservice_db[microservice_constants.MODEL_MAPPING_COLLECTION].insert_one(data)
        return mapping_data.inserted_id
    except Exception as e:
        logger.error("Invalid attributes")
        return app_constants.INVALID_PARAMETERS[microservice_constants.ERROR]


def get_icd_values_from_mapping(mapping_entry, icd):
    """
    This method takes the mapping_entry fetched from mappings collection (dictionary item)
    as well as an icd, and then looks for icd within each object in its ICDs element (array of icd objects)
    will return 3 empty sets if ICD is not found
    :param icd: diagnostic code / ICD
    :param mapping_entry: mapping object fetched by mapping_id from mappings collection
    :return: 3 sets, containing values for hcc, rxhcc, pace
    """
    hcc_vals = set()
    rxhcc_vals = set()
    pace_vals = set()

    try:
        for icd_obj in mapping_entry[app_constants.ICDS]:
            if icd_obj[app_constants.ICD_MAPPING_HEADING] == icd:
                for key in icd_obj:
                    if icd_obj[key]:
                        if app_constants.ICD_VALS_RXHCC in key.lower():
                            rxhcc_vals.add(icd_obj[key])
                        elif (app_constants.ICD_VALS_PACE in key.lower()) or (app_constants.ICD_VALS_ESRD in key.lower()):
                            pace_vals.add(icd_obj[key])
                        elif app_constants.ICD_VALS_HCC in key.lower():
                            hcc_vals.add(icd_obj[key])

    except Exception as e:
        logger.error("invalid mapping_entry received")

    return hcc_vals, rxhcc_vals, pace_vals
