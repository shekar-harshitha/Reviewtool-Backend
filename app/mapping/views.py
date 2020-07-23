import os
import tempfile
from flask_api import status
from flask import make_response
from bson import ObjectId
from flask import flash, redirect
from pyexcel.exceptions import FileTypeNotSupported
from werkzeug.utils import secure_filename

import mapping.constants as app_constants
import mapping.models as models
import constants as microservice_constants
from logger import ICDLogger as logger


def object_id_validation(object_id):
    """
    This method validates the object_id passed is a valid object_id
    :param object_id: value for ObjectID of mapping_id
    :return: bool
    """
    try:
        ObjectId(object_id)
    except Exception as identifier:
        logger.error(str(identifier))
        return False
    return True


def check_get_mapping_request_error(mapping_id):
    """
    This method receives the mapping_id  and validates them via the used methods
    :param mapping_id: value for objectId of mapping_id
    :return: bool, json and status_code
    """
    if not object_id_validation(mapping_id):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INVALID_MAPPING_ID
            }
            , status.HTTP_400_BAD_REQUEST)

        return False, api_response

    if not models.mapping_id_exists(ObjectId(mapping_id)):
        api_response = make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.NOT_EXIST_MAPPING_ID
            }
            , status.HTTP_404_NOT_FOUND)

        return False, api_response

    return True, None


def get_mapping(model, year):
    """
    This method returns all the ICD code objects for a given mapping_id (derived from year/model combo)
    :param year: value for year of mapping_id
    :param model: value for model of mapping_id
    :return: json and status_code
    """
    try:
        mapping_id = models.get_mapping_id(model, year)
        if not mapping_id:
            return make_response(
                {
                    microservice_constants.MESSAGE: app_constants.MAPPING_NOT_FOUND
                }
                , status.HTTP_404_NOT_FOUND
            )

        request_true, api_response = check_get_mapping_request_error(mapping_id)
        if not request_true:
            return api_response

        mapping_entry = models.get_mapping_by_id(ObjectId(mapping_id))
        return make_response(
            {
                microservice_constants.MESSAGE: app_constants.MAPPING_GET_SUCCESS,
                app_constants.MODEL: mapping_entry[app_constants.MODEL],
                app_constants.YEAR: mapping_entry[app_constants.YEAR],
                app_constants.VALID_FROM: mapping_entry[app_constants.VALID_FROM],
                app_constants.VALID_TO: mapping_entry[app_constants.VALID_TO],
                app_constants.ICD_RESPONSE: mapping_entry[app_constants.ICDS]
            }
            , status.HTTP_200_OK)

    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INTERNAL_ERROR
            }
            , status.HTTP_500_INTERNAL_SERVER_ERROR)


def allowed_file(filename):
    """
    This method validates the file extension allowed for uploads
    :param filename: file name with extension
    :return: bool
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app_constants.ALLOWED_EXTENSIONS


def save_file(files):
    """
    This method adds an mapping object in the modelMappings collection
    :param files: files,
    :return:
    """
    app_constants.UPLOAD_FOLDER = tempfile.gettempdir()
    # check if the post request has the file part
    if 'file' not in files:
        flash('No file part')
        return ''
    file = files['file']
    # if user does not select file, browser also
    # submit an empty part without filename
    if file.filename == '':
        flash('No selected file')
        return ''
    if app_constants.UPLOAD_FOLDER == '':
        return ''
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app_constants.UPLOAD_FOLDER, filename))
        return app_constants.UPLOAD_FOLDER + '/' + filename
    return ''


def add_model_mapping(request):
    """
    This function will add modelMapping entry to collection
    :param request: file, model_type, year, valid_from, valid_until
    :return: JSON
    """
    print(len(request.get_array(field_name='files')))
    if not request.files:
        logger.error(app_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )

    model_type = request.form.get(app_constants.MODEL)
    year = request.form.get(app_constants.YEAR)
    valid_from = request.form.get(app_constants.VALID_FROM)
    valid_to = request.form.get(app_constants.VALID_TO)

    # start file upload feature and save to temp dir
    filepath = save_file(request.files)

    if not filepath:
        # logger.error(
        #     app_constants.FILE_UPLOAD_FAILURE[microservice_constants.MESSAGE]
        # )
        return make_response(
            app_constants.FILE_UPLOAD_FAILURE, status.HTTP_400_BAD_REQUEST
        )

    # turn saved xlsx file into collection of json objects, each object represents row
    json_col = models.sheet_to_json_collection(filepath)

    # update/insert encounter collection
    entry = {
        app_constants.MODEL: model_type,
        app_constants.YEAR: year,
        app_constants.VALID_FROM: valid_from,
        app_constants.VALID_TO: valid_to,
        app_constants.ICDS: json_col,
        app_constants.ACTIVE: app_constants.TRUE
    }
    encounter_entry = models.add_mapping_entry(entry)

    if not encounter_entry:
        logger.error(
            app_constants.MAPPING_ENTRY_NOT_CREATED[microservice_constants.MESSAGE]
        )
        return make_response(
            app_constants.MAPPING_ENTRY_NOT_CREATED, status.HTTP_400_BAD_REQUEST
        )

    return make_response(
        {
            microservice_constants.MESSAGE: app_constants.MAPPING_ADD_SUCCESS,

        }
        , status.HTTP_200_OK)


def add_model_mapping_excel(request):
    """
    This function will add modelMapping entry to collection
    :param request: file, model_type, year, valid_from, valid_until
    :return: JSON
    """
    if not request.files:
        logger.error(app_constants.REQUEST_BODY_EMPTY)
        return make_response(
            app_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST
        )
    try:
        mappings = request.get_array(field_name='files')
        model_type = request.form.get(app_constants.MODEL)
        year = request.form.get(app_constants.YEAR)
        valid_from = request.form.get(app_constants.VALID_FROM)
        valid_to = request.form.get(app_constants.VALID_TO)
        json_col = models.array_to_json_collection(mappings[app_constants.HEADING_ROW:])

        # update/insert encounter collection
        entry = {
            app_constants.MODEL: model_type,
            app_constants.YEAR: year,
            app_constants.VALID_FROM: valid_from,
            app_constants.VALID_TO: valid_to,
            app_constants.ICDS: json_col,
            app_constants.ACTIVE: app_constants.TRUE
        }
        encounter_entry = models.add_mapping_entry(entry)

        if not encounter_entry:
            logger.error(
                app_constants.MAPPING_ENTRY_NOT_CREATED
            )
            return make_response(
                app_constants.MAPPING_ENTRY_NOT_CREATED, status.HTTP_400_BAD_REQUEST
            )

    except FileTypeNotSupported as e:
        return make_response(str(e), status.HTTP_400_BAD_REQUEST)

    return make_response(
        {
            microservice_constants.MESSAGE: app_constants.MAPPING_ADD_SUCCESS,

        }
        , status.HTTP_200_OK)


def get_mapping_icd(model, year, icd):
    """
    This method returns hcc,rxhcc and pace/esrd values for ICD code objects for a given mapping_id (derived from year/model combo)
    :param year: value for year of mapping_id
    :param model: value for model of mapping_id
    :param model: value for icd of mapping_id
    :return: json and status_code
    """
    try:
        mapping_id = models.get_mapping_id(model, year)
        if not mapping_id:
            return make_response(
                {
                    microservice_constants.MESSAGE: app_constants.MAPPING_NOT_FOUND
                }
                , status.HTTP_404_NOT_FOUND
            )

        request_true, api_response = check_get_mapping_request_error(mapping_id)
        if not request_true:
            return api_response

        mapping_entry = models.get_mapping_by_id(ObjectId(mapping_id))
        hcc_vals, rxhcc_vals, pace_vals = models.get_icd_values_from_mapping(mapping_entry, icd)

        if not hcc_vals and not rxhcc_vals and not pace_vals:
            return make_response(
                {
                    microservice_constants.MESSAGE: app_constants.ICD_NOT_FOUND_IN_MAPPING
                }
                , status.HTTP_404_NOT_FOUND
            )

        return make_response(
            {
                microservice_constants.MESSAGE: app_constants.MAPPING_GET_ICD_VALUES_SUCCESS,
                app_constants.ICD: icd,
                app_constants.ICD_VALS_HCC: repr(hcc_vals)[1:-1] if len(hcc_vals) > 0 else "",
                app_constants.ICD_VALS_PACE: repr(pace_vals)[1:-1] if len(pace_vals) > 0 else "",
                app_constants.ICD_VALS_RXHCC: repr(rxhcc_vals)[1:-1] if len(rxhcc_vals) > 0 else ""
            }
            , status.HTTP_200_OK)

    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                microservice_constants.MESSAGE: microservice_constants.INTERNAL_ERROR
            }
            , status.HTTP_500_INTERNAL_SERVER_ERROR)
