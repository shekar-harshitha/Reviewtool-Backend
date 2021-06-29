# -*- coding: utf-8 -*-
"""app.medical_record.service.py

This module contains the business logic for MedicalRecords
"""
from datetime import datetime, timezone
from bson.objectid import ObjectId
from dataclasses import dataclass, field, asdict
from collections import Generator
from typing import List

from app.service import service_wrapper
from logger import BaseLogger
import boto3
from botocore.exceptions import ClientError
from marshmallow import ValidationError

from app.attestation.constants import REINSTATE_TYPE
from app.attestation.models import get_attestation_dao_by_meta_data
from app.comments.service import Comment, save_comment
from app.workflow.constants import (
    VALID_WORKFLOW_STATUS,
    VALID_VR_VALIDATION_STATUS,
    VALID_FINAL_REVIEW_STATUS,
)
from app.workflow.views import get_map_of_workflows, get_status_filter_from_status
from app.utils.mongodb_utils.mongodb_utils import invalidate_collection_data_by_medical_record_id
from config import Config
from app.dapr.utils import invoke_microservice_method_using_binding, \
    invoke_ocr_microservice_to_reprocess_medical_record
from app.errors import EntityNotFound
from app.medical_record.models import (
    is_valid_medical_record_id,
    add_medical_record,
    get_medical_record_doa_by_id,
    update_medical_record_dao, get_medical_records_by_batch_id,
    get_medical_record_assigned_to_user_daos
)
from app.medical_record_status.service import (
    create_medical_record_status,
    StateHistory,
    update_medical_record_status_by_id,
    get_medical_record_state_history_by_medical_record_id,
)
from app.models import MONGO_ID
from app.ocr.service import validate_list_of_record_content_id
from app.workflow.constants import WorkflowLabels as WFL
from app.attestation.constants import AttestationPhases as ATTP
from app.attestation.constants import AttestationTypes as ATT
from constants import PAGE_COLLECTION

logger = BaseLogger('Medical Record Service')


@dataclass
class MedicalRecord:
    """MedicalRecord Object"""
    _id: str
    file_name: str
    s3_url: str
    batch_id: str
    medical_record_name: str = field(default=None)
    comment: Comment = field(default=None)
    record_content: list = field(default_factory=list)
    total_pages: int = field(default=0)
    priority: str = field(default='low')
    reject: bool = field(default=False)
    error: dict = field(default_factory=dict)
    confidence_score: float = field(default=0)
    state_id: str = field(default=None)
    assigned_id: str = field(default=None)
    date_assigned: datetime = field(default=None)
    time_stamp: datetime = field(default=None)
    # The below keys are populated when we call the get_batch_meta method
    year: str = field(default=None)
    plan: str = field(default=None)
    type: str = field(default=None)

    def add_record_content_ids(self, record_content: list):
        """Validate and add all ocr page id's"""
        validated_medical_record_ids = validate_list_of_record_content_id(record_content)
        self.record_content += validated_medical_record_ids

    def update_comment(self, comment: Comment):
        """Update comment on MedicalRecord"""
        self.comment = comment

    def update_priority(self, priority):
        """Update priority on MedicalRecord"""
        self.priority = priority

    def update_reject(self, reject):
        """Update reject on MedicalRecord"""
        self.reject = reject

    def update_error(self, error):
        """Update error on MedicalRecord"""
        self.error = error

    def update_confidence_score(self, confidence_score):
        """Update confidence score on MedicalRecord"""
        self.confidence_score = confidence_score

    def update_state_id(self, state_id):
        """Update state on MedicalRecord"""
        self.state_id = state_id

    def update_assigned_id(self, assigned_id: str = None, date_assigned: datetime = None):
        """
        On the medical record set assigned_id to provided assigned_id value if it is None
        date_assigned should also be set to None else date_assigned should be set to the provided
        date_assigned value.

        Args:
            assigned_id: User Id
            date_assigned: DateTime when MR was assigned None if assigned_id is none
        """
        self.assigned_id = assigned_id
        self.date_assigned = date_assigned if assigned_id else None

    def get_batch_meta(self):
        """populate batch meta data"""
        year, plan, _type = get_medical_record_batch_meta_data_by_medical_record(self)
        self.year = year
        self.plan = plan
        self.type = _type
        return self

    def get_is_vr_validated(self):
        """populate vr_validated_flag"""
        return self


def generate_medical_record_name(
        batch_id: str,
        file_name: str
) -> str:
    """generate medical record name"""
    from app.batch.service import get_batch_by_id
    batch = get_batch_by_id(batch_id)
    medical_record_name = f"{batch.batch_name}_{file_name}"
    return medical_record_name


def generate_medical_record(
    _id: str,
    file_name: str,
    s3_url: str,
    batch_id: str,
    record_content: list,
    total_pages: int = None,
    medical_record_name: str = None,
    date_assigned: datetime = None,
    time_stamp: datetime = None,
    **kwargs,
) -> MedicalRecord:
    """Generate a Medical Record

    Args:
        _id: data base id for a medical record
        file_name: name of medical record file
        medical_record_name: Human readable name
        s3_url: link to s3 url
        batch_id: database id for parent batch
        total_pages: total pages on the MedicalRecord
        record_content: list of id's for ocr pages
        time_stamp: UTC datetime of medical record

    Returns:
        MedicalRecord
    """
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)

    if medical_record_name is None:
        medical_record_name = generate_medical_record_name(batch_id=batch_id,file_name=file_name)

    return MedicalRecord(
        _id=_id,
        file_name=file_name,
        medical_record_name=medical_record_name,
        s3_url=s3_url,
        batch_id=batch_id,
        record_content=record_content,
        total_pages=total_pages,
        date_assigned=date_assigned,
        time_stamp=time_stamp,
        **kwargs
    )


def validate_list_of_medical_record_id(medical_record_ids: list = None) -> list:
    """Validates a list of medical record ids

    Args:
        medical_record_ids: list of MedicalRecord ids or None

    Returns:
        List of validated medical record ids
    """
    if not medical_record_ids:
        return []

    return [_id for _id in medical_record_ids if is_valid_medical_record_id(_id, True)]


@service_wrapper(logger=logger, msg='Create Medical Record', details=['file_name', 'batch_id'])
def create_medical_record(
    file_name: str,
    s3_url: str,
    batch_id: str,
    total_pages: int,
    medical_record_name: str = None,
    time_stamp: datetime = None
) -> dict:
    """Create a MedicalRecord

    Create a MedicalRecord for given record_content.

    Args:
        file_name: name of medical record file
        s3_url: link to s3 contain
        batch_id: database id for parent Batch
        total_pages: total pages on the MedicalRecord
        medical_record_name: Human readable MedicalRecord identifier
        time_stamp: UTC datetime of medical record

    Returns:
        MedicalRecord as dict.
    """
    from app.batch.service import get_batch_by_id, update_batch
    batch = get_batch_by_id(batch_id)
    validated_batch_id = batch._id

    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)

    if medical_record_name is None:
        medical_record_name = generate_medical_record_name(batch_id=batch_id, file_name=file_name)

    medical_record_id = add_medical_record(
        file_name=file_name,
        s3_url=s3_url,
        batch_id=validated_batch_id,
        medical_record_name=medical_record_name,
        total_pages=total_pages,
        time_stamp=time_stamp
    )

    if medical_record_id:
        medical_record = get_medical_record_by_id(
            medical_record_id,
            get_status=False,
            return_raw=True
        )
        create_medical_record_status(medical_record_id)
        batch.add_medical_records([medical_record[MONGO_ID]])
        update_batch(batch)

        return medical_record

    raise EntityNotFound(f'unable to find medical_record_id with id:{medical_record_id} after creation')


@service_wrapper(logger=logger, msg='Get Medical Record by Id', details=['medical_record_id'])
def get_medical_record_by_id(
    medical_record_id: str,
    return_raw: bool = False,
    get_status: bool = False,
    get_batch_meta: bool = False,
) -> MedicalRecord or dict:
    """
    Get MedicalRecord by ID

    Args:
        medical_record_id: MedicalRecord id
        return_raw: should be returned as a dict
        get_status: get Medical record status,
        get_batch_meta: get batch meta data,

    Returns:
        MedicalRecord or dict representation
    """
    medical_record_raw = get_medical_record_doa_by_id(medical_record_id)
    if not medical_record_raw:
        raise EntityNotFound(f"MedicalRecord id:{medical_record_id} does not exist")

    medical_record = generate_medical_record(
        **medical_record_raw
    )

    if get_batch_meta:
        medical_record.get_batch_meta()

    if return_raw:
        return asdict(medical_record)

    return medical_record


@service_wrapper(logger=logger, msg='Get Medical Record for Workflow', details=['user_id', 'status'])
def get_medical_records_for_workflow(
        user_id: str, status: str = None, pagination: dict = None, query: dict = None
) -> (List[dict], dict):
    """Get medical records assigned to user and apply filters if provided.

    if status is present
        if status in VALID_VR_VALIDATION_STATUS
            filter on all VALID_VR_VALIDATION_STATUS
        if status in VALID_FINAL_REVIEW_STATUS
            filter on all VALID_FINAL_REVIEW_STATUS
        else:
            filter on MR status

    if pagination data is present paginate request

    if query is present perform contains search on provide field.

    Args:
        user_id: User id
        status: filter on MR status can be label or ObjectId
        pagination: pagination data
        query: query data

    Returns:
        List of Medical Records, pagination
    """
    from app.authentication.models import get_user_v2
    valid_user_id = user_id if get_user_v2(user_id) else None

    if not valid_user_id:
        raise ValidationError(f'User id: {user_id} does not exist')

    status_filter = None
    if status is not None:
        status_filter = get_status_filter_from_status(status)

    medical_records, pagination_response = get_medical_records_assigned_to_user(
        user_id,
        status_filter,
        pagination,
        query,
    )

    return (
        [asdict(generate_medical_record(**medical_record)) for medical_record in medical_records],
        pagination_response
    )


def sort_medical_records_by_priority(medical_records: List[MedicalRecord]) -> List[MedicalRecord]:
    """Sort MedicalRecords by Priority.

    1st High
    2nd Medium
    3rd Low

    Args:
        medical_records: List of MedicalRecords

    Returns:
        List MedicalRecords
    """
    score = dict(high=2, medium=1, low=0)

    return sorted(medical_records, key=lambda x: score[x.priority], reverse=True)


@service_wrapper(logger=logger, msg='Get Medical Records Assigned to User', details=['user_id', 'status'])
def get_medical_records_assigned_to_user(
        user_id: str,
        status: list = None,
        pagination: dict = None,
        query: dict = None,
) -> (Generator, dict):
    """Get a list of MedicalRecords assigned to a given User.

    Args:
        user_id: User id
        status: list of MR status to filter
        pagination: pagination data
        query: query data

    Returns:
        List of MedicalRecords, pagination
    """
    medical_records, pagination_response = get_medical_record_assigned_to_user_daos(
        user_id,
        status,
        pagination,
        query
    )
    return medical_records, pagination_response


@service_wrapper(logger=logger, msg='Update Medical Record by Id', details=['medical_record_id'])
def update_medical_record_by_id(
    medical_record_id: str,
    priority: str = None,
    reject: bool = False,
    error: dict = None,
    confidence_score: float = None,
    state_id: str = None,
    assigned_id: str = None,
    comment: str = None,
) -> dict:
    """Update MedicalRecord by id

    Args:
        medical_record_id: MedicalRecord id
        priority: priority enum
        reject: reject status
        error: illegible MR information
        state_id: Current State of Medical Record
        assigned_id: User id Medical Record is assigned to
        confidence_score: DEPRECATED service level confidence score
        comment: DEPRECATED comment for medical record
            (to update comment see comments.service)

    Returns:
        MedicalRecord id
    """
    medical_record = get_medical_record_by_id(
        medical_record_id
    )

    # this check must be done first due to a new fetch of MR after update
    if assigned_id != medical_record.assigned_id:
        update_medical_record_status_by_id(
            medical_record.state_id,
            medical_record._id,
            assigned_id,
        )
        medical_record = get_medical_record_by_id(
            medical_record_id
        )

    if priority:
        medical_record.update_priority(priority)

    if reject:
        # update medical record state history to add rejected
        from app.workflow.models import workflow_id_from_workflow_collection
        reject_id = str(workflow_id_from_workflow_collection("Rejected")["_id"])
        reason = error['rationale']
        update_medical_record_status_by_id(reject_id, medical_record._id, reason=reason)
        medical_record.update_reject(reject)

    if error:
        medical_record.update_error(error)

    if confidence_score:
        medical_record.update_confidence_score(confidence_score)

    # dont use ObjectId outside of Model layer.
    if state_id:
        medical_record.update_state_id(ObjectId(state_id) if state_id != '' else None)

    updated_medical_record = update_medical_record(medical_record)
    return asdict(updated_medical_record)


@service_wrapper(
    logger=logger,
    msg='Update Medical Record',
    details=['medical_record._id', 'medical_record.file_name', 'medical_record.batch_id']
)
def update_medical_record(medical_record) -> MedicalRecord:
    """Update MedicalRecord

    Returns:
        Updated MedicalRecord
    """
    raw_medical_record = asdict(medical_record)
    medical_record_id = update_medical_record_dao(raw_medical_record)

    if medical_record_id:
        return get_medical_record_by_id(medical_record_id)

    raise EntityNotFound(f"MedicalRecord Id:{raw_medical_record[MONGO_ID]} was not updated")


@service_wrapper(logger=logger, msg='Get Medical Records By Batch Id', details=['batch_id', 'status_filter'])
def get_medical_records_by_batch_id_with_status(
        batch_id: str,
        status_filter: str = None,
        pagination: dict = None,
        query: dict = None,
) -> (List[MedicalRecord], dict):
    """Get all MedicalRecords by Batch id

    Args:
        batch_id: Batch database id
        status_filter: list of MR status to filter
        pagination: pagination data
        query: query data

    Returns:
        MedicalRecord list and pagination response
    """
    raw_medical_records, pagination_resp = get_medical_records_by_batch_id(
        batch_id,
        status_filter,
        pagination,
        query
    )

    medical_records_with_status = [
        generate_medical_record(**raw_medical_record)
        for raw_medical_record in raw_medical_records
    ]

    return medical_records_with_status, pagination_resp


@service_wrapper(
    logger=logger,
    msg='Get Medical Records Batch Metadata By Medical Record',
    details=['medical_record._id', 'medical_record.file_name', 'medical_record.batch_id']
)
def get_medical_record_batch_meta_data_by_medical_record(
        medical_record: MedicalRecord
) -> (str, str, str):
    """Get the Batch the MedicalRecord is related too by Batch id

    Args:
        medical_record: MedicalRecord Object

    Returns:
        year, plan, type
    """
    from app.batch.service import get_batch_by_id

    batch_id = medical_record.batch_id

    batch = get_batch_by_id(batch_id)

    plan = batch.plan
    _type = batch.type
    year = batch.year

    return year, plan, _type


@service_wrapper(logger=logger, msg='Create PreSigned URL', details=['bucket_name', 'object_name'], throw=False)
def create_presigned_url(bucket_name, object_name, expiration=1800):
    """Generate a presigned URL to share an S3 object

    :param bucket_name: string
    :param object_name: string
    :param expiration: Time in seconds for the presigned URL to remain valid
    :return: Presigned URL as string. If error, returns None.
    """
    # secret keys
    AWS_S3_CREDS = {
        "aws_access_key_id": Config.AWS_ACCESS_KEY,
        "aws_secret_access_key": Config.AWS_SECRET_KEY
    }
    # Generate a presigned URL for the S3 object
    s3_client = boto3.client('s3', **AWS_S3_CREDS)
    response = s3_client.generate_presigned_url(
        'get_object',
        Params={'Bucket': bucket_name, 'Key': object_name},
        ExpiresIn=Config.S3_SIGNED_URL_EXPIRATION
    )
    # The response contains the presigned URL
    return response


@service_wrapper(logger=logger, msg='Get Medical Record PDF', details=['medical_record_id'])
def get_medical_record_pdf(medical_record_id: str) -> dict:
    """Get medical record pdf data.

    Args:
        medical_record_id: MedicalRecord Id

    Returns:
        pdf data
    """
    from app.utils.aws_utils.s3_utils import get_bucket_and_key, check_if_file_exist_in_s3, get_aws_signed_url
    medical_record = get_medical_record_by_id(medical_record_id)
    s3_url = medical_record.s3_url

    # logic copied from patient.views.signed_url
    s3_bucket, s3_key, _ = get_bucket_and_key(s3_url)
    return create_presigned_url(s3_bucket, s3_key)


@service_wrapper(logger=logger, msg='Start ICD Extraction', details=['medical_record_id'])
def start_icd_extraction(medical_record_id: str, encounters: list) -> bool:
    """
    Method that starts ICD extraction for given encounters Medical Id.

    Args:
        medical_record_id: Medical Record Id
        encounters: Encounters for Medical Record

    Returns:
        Bool True if service was started
    """
    medical_record = get_medical_record_by_id(
        medical_record_id=medical_record_id,
        get_batch_meta=True)
    encounter_ids = [str(encounter._id) for encounter in encounters]
    if len(encounter_ids) > 0:
        request_object = {
            "encounterIds": encounter_ids,
            "medicalRecordId": medical_record_id,
            'batchYear': medical_record.year
        }
        logger.info(f'Starting ICD extraction for MedicalRecord id:{medical_record_id} Encounters {encounter_ids}')
        # invoke legacy rules to perform icd extraction
        if Config.ACTIVATE_LEGACY_RULES:
            invoke_microservice_method_using_binding("nlp-icd-extraction", request_object)
        # invoke icd model to perform icd extraction
        if Config.ACTIVATE_ICD_MODEL:
            invoke_microservice_method_using_binding("ml-icd-extraction", request_object)
        return True
    else:
        logger.info(f'ICD extraction for MedicalRecord id:{medical_record_id} was skiped due to no encounters found')
        return False


@service_wrapper(logger=logger, msg='Update Fields on Medical Record', details=['medical_record_id'])
def update_fields_on_medical_record(medical_record_id: str, state_history: StateHistory):
    """Update Medical Record based on most state_history provided

    Args:
        medical_record_id: MedicalRecord Id
        state_history: Most recent StateHistory object.

    Returns:
        Updated Medical Record
    """
    medical_record = get_medical_record_by_id(medical_record_id)
    medical_record.state_id = state_history.state
    medical_record.update_assigned_id(state_history.assignee, state_history.time_stamp)

    medical_record = update_medical_record(medical_record)
    return medical_record


@service_wrapper(
    logger=logger,
    msg='Reinstate Medical Record',
    details=['medical_record_id', 'user_id', 'comment', 'assigned_to_id']
)
def reinstate_medical_record(
        medical_record_id: str,
        user_id: str,
        comment: str,
        assigned_to_id: str or None,
        soft_reject: bool = False
) -> dict:
    """
    Reinstate medical record to previous state.

    if soft_reject is True
        get mr status sorted by time.
        loop over till find last valid status.
        set MR to found status.
    else:
        delete reject report if any.
        set MR to Waiting for VR Validation.

    Args:
        medical_record_id: Medical Record id
        user_id: User id assigned medical record
        comment: User entered attestation comment
        assigned_to_id: User id medical Record should be assigned to
        soft_reject: does this reinstate come from soft reject

    Returns:
        MedicalRecord
    """
    from app.attestation.service import create_reinstate_medical_record_attestation
    from app.workflow.models import workflow_id_from_workflow_collection
    from app.reporting.service import delete_reject_report_entry
    from app.authentication.models import get_user_v2

    medical_record = get_medical_record_by_id(medical_record_id)

    user = get_user_v2(user_id)
    if user is None:
        raise EntityNotFound(f'User id:{user_id} does not exist.')

    user_assigned_to = get_user_v2(assigned_to_id)
    if user_assigned_to is None:
        raise EntityNotFound(f'User id:{user_assigned_to} does not exist.')

    status = None

    if soft_reject:
        # Reinstate soft reject to previous state
        state_history = get_medical_record_state_history_by_medical_record_id(medical_record_id)
        status = None
        soft_reject_id = str(workflow_id_from_workflow_collection("Soft Reject")["_id"])
        # find first non soft reject status
        for history in state_history.state_history:
            current_status = history.state
            if soft_reject_id != current_status:
                status = current_status
                break
    else:
        delete_reject_report_entry(medical_record_id)
        status = str(workflow_id_from_workflow_collection("Waiting for VR Validation")["_id"])

    # create attestation
    create_reinstate_medical_record_attestation(
        medical_record_id,
        user_id,
        comment,
        assigned_to_id,
    )

    # Update MR status to last known status
    updated_status = update_medical_record_status_by_id(status, medical_record._id, assigned_to_id)

    # add attestation comment to comment collection and update MR with comment.
    comment = save_comment(
        medical_record_id=medical_record_id,
        user_id=user_id,
        comment=comment,
        comment_type=REINSTATE_TYPE
    )
    return asdict(medical_record)


@service_wrapper(logger=logger, msg='Reprocess Medical Record', details=['medical_record_id', 'user_id'])
def reprocess_medical_record(
        medical_record_id: str,
        user_id: str,
) -> dict:
    """Reprocess medical record in ML service.

    Args:
        medical_record_id: Medical Record id
        user_id: User id assigned medical record

    Returns:
        MedicalRecord
    """
    from app.attestation.service import create_ocr_failure_attestation
    from app.authentication.models import get_user_v2
    from app.workflow.models import workflow_id_from_workflow_collection

    user = get_user_v2(user_id)
    if user is None:
        raise EntityNotFound(f'User id:{user_id} does not exist.')

    # create attestation for OCR Failure
    create_ocr_failure_attestation(
        medical_record_id=medical_record_id,
        attestation_type=WFL.OCR_FAILURE,
        phase=ATTP.OCR_FAILURE_PHASES.REPROCESS,
        user_id=user_id
    )

    # update medical record status
    workflow_id = str(workflow_id_from_workflow_collection(WFL.OCR_IN_PROGRESS)[MONGO_ID])
    update_medical_record_status_by_id(
        work_flow_id=workflow_id,
        entity_id=medical_record_id
    )

    # get ocr failure details
    ocr_failure_attestations = get_attestation_dao_by_meta_data(
        entity_id=medical_record_id,
        attestation_type=ATT.OCR_FAILURE,
        phase=ATTP.OCR_FAILURE_PHASES.FAILED
    )
    ocr_failure_page_number = ocr_failure_attestations['details']['page_number']

    # get updated medical record
    medical_record = get_medical_record_by_id(medical_record_id, return_raw=True)

    # invalidate previous OCR processed data for medical record
    invalidate_collection_data_by_medical_record_id(
        collection=PAGE_COLLECTION,
        medical_record_id=medical_record_id,
        additional_filter={'page_number': {'$gte': ocr_failure_page_number}}
    )

    # trigger medical record for reprocessing
    invoke_ocr_microservice_to_reprocess_medical_record(medical_record, ocr_failure_page_number)

    return medical_record
