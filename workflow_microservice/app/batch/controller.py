# -*- coding: utf-8 -*-
"""app.batch.controller.py

This module handles the api layer for all batch CRUD methods.
"""
from dataclasses import asdict

from flask import request, Blueprint, Response, make_response
from flask_jwt_extended import jwt_required

from app.icd_model_mapping.constants import plans
from logger import BaseLogger
import constants as const
from app.schema import PaginationRequestSchema
from manage import admin_required
from app.controller import controller_wrapper
from app.batch.constants import BATCHES_V2, BATCHES
from app.batch.schema import (
    APIAddBatchRequestSchema, APIUpdateBatchRequestSchema, APIAddBatchResponseSchema,
    APIGetBatchesResponseSchema, APIUpdateBatchResponseSchema,
)
from app.batch.service import (
    create_batch, get_all_batches, get_batch_by_id, update_batch_by_batch_id,
    get_medical_records, get_batches_by_workflow_status_id, get_batches_for_report
)
from app.label_position.service import get_label_positions_by_medical_record_id
from app.medical_record.constants import MEDICAL_RECORDS
from app.medical_record.schema import APIListOfMedicalRecordResponseSchema, APIGetWorkflowMedicalRecordQuery

batches = Blueprint(BATCHES_V2, __name__)

logger = BaseLogger('Batch Controller')

@batches.route("/", methods=[const.POST])
@jwt_required
@admin_required
@controller_wrapper(
    logger=logger,
    msg='Create new Batches',
    details=['year', 'plan', 'provider', 'customer', 'priority', 'type']
)
def add_batch() -> Response:
    """
    add a Batch object to the database.
    ---
    post:
        tags:
            - Batch
        description: Create a Batch. optionally provide a list of Medical Record id to link.
        parameters: []
        requestBody:
            content:
                application/json:
                    schema: APIAddBatchRequestSchema
        responses:
            "200":
                description: created batch data
                content:
                    application/json:
                        schema: APIAddBatchResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIAddBatchRequestSchema()
    response_schema = APIAddBatchResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = create_batch(**validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@batches.route("/", methods=[const.GET])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Get All Batches')
def get_batches() -> Response:
    """
    Get all the batches as a list of batches.
    Only Accessible from Admin type user.
    ---
    get:
        tags:
            - Batch
        description: Get all Batches.
        parameters:
            - in: header
              schema: JWTAuthorizationSchema
            - in: query
              schema: PaginationRequestSchema
        requestBody: {}
        responses:
            "200":
                description: retrieved all batches.
                content:
                    application/json:
                        schema: APIGetBatchesResponseSchema
        security:
            - bearerAuth: []
    """
    pagination_schema = PaginationRequestSchema()
    pagination = pagination_schema.get_pagination_values(request.values)
    response_schema = APIGetBatchesResponseSchema()
    response_list, pagination_resp = get_all_batches(pagination=pagination)
    response_envelope = {BATCHES: response_list, **pagination_resp}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@batches.route("/<batch_id>", methods=[const.GET])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Get Batch By Id', details=['batch_id'])
def get_batch(batch_id: str) -> Response:
    """
    Get a batch by Batch id as a list of batches.
    Only Accessible from Admin type user.
    ---
    get:
        tags:
            - Batch
        description: Get Batch by Batch ID.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        requestBody: {}
        responses:
            "200":
                description: retrieved batch
                content:
                    application/json:
                        schema: APIGetBatchesResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APIGetBatchesResponseSchema()
    raw_batch = get_batch_by_id(batch_id, True)
    response_envelope = {BATCHES: [raw_batch]}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@batches.route("/<batch_id>", methods=[const.PUT])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Update Batch By Id', details=['batch_id'])
def update_batch(batch_id: str) -> Response:
    """
    Update batch by batch id.
    Accepts a list of Objects to update identified by batch_id.
    editable fields ['priority', 'medical_records', 'metadata']
    Only Accessible from Admin type user.
    ---
    put:
        tags:
            - Batch
        description: Update Batch by Batch ID.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
        requestBody:
            content:
                application/json:
                    schema: APIUpdateBatchRequestSchema
        responses:
            "200":
                description: retrieved batch
                content:
                    application/json:
                        schema: APIUpdateBatchResponseSchema
        security:
            - bearerAuth: []
    """
    request_schema = APIUpdateBatchRequestSchema()
    response_schema = APIUpdateBatchResponseSchema()
    validated_request = request_schema.load(request.json)
    response_dict = update_batch_by_batch_id(batch_id=batch_id, **validated_request)
    validated_response = response_schema.dump(response_dict)
    return make_response(validated_response, 200)


@batches.route("/<batch_id>/medical-records", methods=[const.GET])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Get Batch Medical Records By Id', details=['batch_id'])
def get_batches_medical_records(batch_id: str) -> Response:
    """
    Get a MedicalRecord by MedicalRecord Id as a list of batches.
    ---
    get:
        tags:
            - Batch
        description: Get MedicalRecord by MedicalRecord ID.
        parameters:
            - name: batch_id
              in: path
              required: true
              schema:
                type: string
            - in: query
              schema: APIGetWorkflowMedicalRecordQuery
        requestBody: {}
        responses:
            "200":
                description: retrieved Medical Record
                content:
                    application/json:
                        schema: APIListOfMedicalRecordResponseSchema
        security:
            - bearerAuth: []
    """
    query_param_schema = APIGetWorkflowMedicalRecordQuery()
    response_schema = APIListOfMedicalRecordResponseSchema()
    # get query params
    validated_query_params = query_param_schema.load(request.values)
    status = validated_query_params.get('status')
    pagination = query_param_schema.get_pagination_values(request.values)
    query = query_param_schema.get_search_values(request.values)
    # get medical records
    medical_records, pagination_resp = get_medical_records(
        batch_id,
        status=status,
        pagination=pagination,
        query=query,
    )
    response_envelope = {MEDICAL_RECORDS: medical_records, **pagination_resp}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@batches.route("/batch-status/<workflow_id>", methods=[const.GET])
@jwt_required
@admin_required
@controller_wrapper(logger=logger, msg='Get Batches By Status Id', details=['workflow_id'])
def get_batches_by_status_id(workflow_id: str) -> Response:
    """
    Get all batches by its current Batch Status Id.
    ---
    get:
        tags:
            - Batch
        description: Get all batches by its current Batch Status Id.
        parameters:
            - name: workflow_id
              in: path
              required: true
              schema:
                type: string
        responses:
            "200":
                description: Batches by its current Batch Status Id.
                content:
                    application/json:
                        schema: APIGetBatchesResponseSchema
        security:
            - bearerAuth: []
    """
    response_schema = APIGetBatchesResponseSchema()
    response_list = get_batches_by_workflow_status_id(workflow_id)
    response_envelope = {BATCHES: response_list}
    validated_response = response_schema.dump(response_envelope)
    return make_response(validated_response, 200)


@batches.route("/generate-batch-report/<batch_id>", methods=[const.POST])
@jwt_required
@controller_wrapper(logger=logger, msg='Create Batch Report by Batch Id', details=['batch_id'])
def generate_report_by_batch_id(batch_id) -> Response:
    """
    Generate report for a batch.
    Only Accessible from Admin type user.
    ---
    get:
        tags:
            - Batch
        description: Generate report for a Batch.
        parameters: []
        requestBody: {}
        responses:
            "200":
                description: generate report for a batch.
                content:
                    application/json:
                        schema: csv
        security:
            - bearerAuth: []
    """
    import flask_excel as excel
    import datetime
    from manage import app
    from app.encounter.schema import (
        ListOfEncounters,
    )
    from app.encounter.service import (
        get_encounters_by_medical_record_id,
    )
    from app.encounter.constants import ENCOUNTERS
    from app.ocr.service import (
        get_ocr_page_by_id,
    )
    from app.icd_model_mapping.service import get_icd_meta_data_by_id
    from app.label.constants import LABELS
    from app.label.schema import ListOfLabelMetaData
    from app.label.service import get_all_labels_meta_data

    batch = get_batch_by_id(batch_id)
    batch_plan = batch.plan
    start_time = datetime.datetime.now()

    logger.info(f"Generate report start time: {start_time}", {'batch_id': batch_id})
    report_data_list = []
    header_list = [
        "File Name", 
        "Page Count",
        "Patient Name", 
        "PtN Page", 
        "Patient DOB", 
        "PD Page", 
        "Provider Name", 
        "PrN Page", 
        "Provider Credential", 
        "Pr Cred Page", 
        "Provider Signature", 
        "PrSig Page", 
        "Date of Service", 
        "DOS Page", 
        "HCC Found Y/N", 
        "ICD Dx Code", 
        "ICD Page"
    ]
    if batch_plan == plans.COMMERCIAL:
        header_list.append("HHS CC Category")
    if batch_plan == plans.MEDICARE:
        header_list.extend([
            'HCC V21 Category',
            'HCC V22 Category',
            'HCC V23 Category',
            'HCC V24 Category',
            'HCC V05 Category'
        ])
    report_data_list.append(header_list)

    # get all VR labels
    response_schema = ListOfLabelMetaData()
    raw_labels = get_all_labels_meta_data()
    response_envelope = {LABELS: raw_labels}
    labels_validated_request = response_schema.dump(response_envelope)
    vr_labels_dict = {}
    for label in labels_validated_request[LABELS]:
        if label['label'] == 'Patient_Name' or \
                label['label'] == 'Patient_DOB' or \
                label['label'] == 'Provider_Name' or \
                label['label'] == 'Provider_Credential' or \
                label['label'] == 'Provider_Signature' or \
                label['label'] == 'DOS':
            vr_labels_dict[label['Id']] = label['label']

    # get medical records for batch
    response_schema = APIListOfMedicalRecordResponseSchema()
    medical_records = get_medical_records(str(batch_id))
    response_envelope = {MEDICAL_RECORDS: medical_records}
    medical_records_validated_response = response_schema.dump(response_envelope) 

    # looping over each MR to get meta data of encounter.
    for medical_record in medical_records_validated_response['medicalRecords']:
        diff_from_start_time = (datetime.datetime.now() - start_time).seconds
        print(f"Get MR Meta Data for ID: {medical_record['Id']}"
              f"diff from start time: {diff_from_start_time}")
        file_name = medical_record['medicalRecordName']
        total_pages = medical_record['totalPages']
        medical_record_id = medical_record['Id']
        response_schema = ListOfEncounters()
        encounters = get_encounters_by_medical_record_id(medical_record_id, return_raw=True)
        label_positions = [asdict(lp) for lp in
           get_label_positions_by_medical_record_id(medical_record_id=medical_record_id, service='vr')]
        vr_label_positions = [lp for lp in label_positions if lp['service'] == 'vr']
        icd_label_positions = [lp for lp in label_positions if lp['service'] == 'icd']
        response_envelope = {ENCOUNTERS: encounters}
        encounters_validated_response = response_schema.dump(response_envelope)

        for encounter in encounters_validated_response['encounters']:
            diff_from_start_time_encounter = (datetime.datetime.now() - start_time).seconds
            print(f"Get Encounter Meta Data for Encounter ID: {encounter['Id']}"
                  f"for Medical Record with ID: {medical_record['Id']}"
                  f"diff from start time: {diff_from_start_time_encounter}")
            batch_mr_encounter_items_list = []
            batch_mr_encounter_items_list.append(file_name)
            batch_mr_encounter_items_list.append(total_pages)
            patient_name = ""
            patient_name_page = None
            patient_dob = ""
            patient_dob_page = None
            provider_name = ""
            provider_name_page = None
            provider_credential = ""
            provider_credential_page = None
            provider_signature = ""
            provider_signature_page = None
            dos = ""
            dos_page = None

            for vr_label in (vr_label for vr_label in vr_label_positions if vr_label['label_id'] in vr_labels_dict):
                diff_from_start_time_VR_Labels = (datetime.datetime.now() - start_time).seconds
                print(f"Get Encounter VR Meta Data for Encounter ID: {encounter['Id']}"
                      f"for Medical Record with ID: {medical_record['Id']}"
                      f"diff from start time: {diff_from_start_time_VR_Labels}")
                # patient name
                if vr_labels_dict[vr_label['labelId']] == 'Patient_Name':
                    patient_name = vr_label['locations'][0]['value']
                    ocr_page = get_ocr_page_by_id(vr_label['locations'][0]['pageId'], True)
                    patient_name_page = ocr_page['page_number']
                # patient dob
                if vr_labels_dict[vr_label['labelId']] == 'Patient_DOB':
                    patient_dob = vr_label['locations'][0]['value']
                    ocr_page = get_ocr_page_by_id(vr_label['locations'][0]['pageId'], True)
                    patient_dob_page = ocr_page['page_number']
                # provider name
                if vr_labels_dict[vr_label['labelId']] == 'Provider_Name':
                    provider_name = vr_label['locations'][0]['value']
                    ocr_page = get_ocr_page_by_id(vr_label['locations'][0]['pageId'], True)
                    provider_name_page = ocr_page['page_number']
                # provide credential
                if vr_labels_dict[vr_label['labelId']] == 'Provider_Credential':
                    provider_credential = vr_label['locations'][0]['value']
                    ocr_page = get_ocr_page_by_id(vr_label['locations'][0]['pageId'], True)
                    provider_credential_page = ocr_page['page_number']
                # provider signature
                if vr_labels_dict[vr_label['labelId']] == 'Provider_Signature':
                    provider_signature = vr_label['locations'][0]['value']
                    ocr_page = get_ocr_page_by_id(vr_label['locations'][0]['pageId'], True)
                    provider_signature_page = ocr_page['page_number']
                # date of service
                if vr_labels_dict[vr_label['labelId']] == 'DOS':
                    dos = vr_label['locations'][0]['value']
                    ocr_page = get_ocr_page_by_id(vr_label['locations'][0]['pageId'], True)
                    dos_page = ocr_page['page_number']
                if patient_name != "" and patient_dob != "" and provider_name != "" and provider_credential != "" and dos != "":
                    break
            
            batch_mr_encounter_items_list.append(patient_name)
            batch_mr_encounter_items_list.append(patient_name_page)
            batch_mr_encounter_items_list.append(patient_dob)
            batch_mr_encounter_items_list.append(patient_dob_page)
            batch_mr_encounter_items_list.append(provider_name)
            batch_mr_encounter_items_list.append(provider_name_page)
            batch_mr_encounter_items_list.append(provider_credential)
            batch_mr_encounter_items_list.append(provider_credential_page)
            batch_mr_encounter_items_list.append(provider_signature)
            batch_mr_encounter_items_list.append(provider_signature_page)
            batch_mr_encounter_items_list.append(dos)
            batch_mr_encounter_items_list.append(dos_page)
            if len(icd_label_positions) > 0:

                for icd_label in icd_label_positions:
                    diff_from_start_time_ICD_Labels = (datetime.datetime.now() - start_time).seconds
                    logger.info(f"Get Encounter VR Meta Data for Encounter ID: {encounter['Id']}"
                          f"for Medical Record with ID: {medical_record['Id']}"
                          f"diff from start time: {diff_from_start_time_ICD_Labels}", {'batch_id': batch_id})
                    try:
                        # get icd label by id
                        icd_label_meta_data = get_icd_meta_data_by_id(str(icd_label['label_id']), True)
                        ocr_page = get_ocr_page_by_id(icd_label['locations'][0]['page_id'], True)
                        batch_mr_encounter_icd_items_list = batch_mr_encounter_items_list.copy()
                        batch_mr_encounter_icd_items_list.append("Y")
                        batch_mr_encounter_icd_items_list.append(icd_label_meta_data['icd_code'])
                        batch_mr_encounter_icd_items_list.append(ocr_page['page_number'])
                        if batch_plan == plans.COMMERCIAL:
                            batch_mr_encounter_icd_items_list.append(icd_label_meta_data['cc'])
                        if batch_plan == plans.MEDICARE:
                            batch_mr_encounter_icd_items_list.append(icd_label_meta_data['v21'])
                            batch_mr_encounter_icd_items_list.append(icd_label_meta_data['v22'])
                            batch_mr_encounter_icd_items_list.append(icd_label_meta_data['v23'])
                            batch_mr_encounter_icd_items_list.append(icd_label_meta_data['v24'])
                            batch_mr_encounter_icd_items_list.append(icd_label_meta_data['v05'])
                        report_data_list.append(batch_mr_encounter_icd_items_list)                            
                    except Exception:
                        report_data_list.append(batch_mr_encounter_items_list)
            else:
                batch_mr_encounter_items_list.append("N")
                report_data_list.append(batch_mr_encounter_items_list)

    excel.init_excel(app)
    extension_type = "csv"
    filename = "Cognisight_Comm_Output " + datetime.datetime.now().strftime("%d_%B_%Y") + "." + extension_type
    logger.info(f"Generate report end time: {datetime.datetime.now()}", {'batch_id': batch_id})
    return make_response(excel.make_response_from_array(report_data_list, file_type=extension_type, file_name=filename), 200)
