# -*- coding: utf-8 -*-
"""v2.medical_record.service.py

This module contains the business logic for MedicalRecords
"""
from dataclasses import dataclass, field, asdict
from typing import List

import boto3
from botocore.exceptions import ClientError

from config import Config
from manage import app
from v2.medical_record import medical_record_v2_logger
from v2.medical_record.models import (
    is_valid_medical_record_id,
    add_medical_record,
    get_medical_record_doa_by_id,
    update_medical_record_dao, get_medical_records_by_batch_id,
)
from v2.medical_record_status.service import (
    create_medical_record_status,
    get_current_medical_record_status_by_medical_record_id,
)
from v2.models import MONGO_ID
from v2.ocr.service import validate_list_of_record_content_id


@dataclass
class MedicalRecord:
    """MedicalRecord Object"""
    _id: str
    medical_record_name: str
    s3_url: str
    batch_id: str
    comment: str = field(default='')
    record_content: list = field(default_factory=list)
    total_pages: int = field(default=0)
    # The below keys are populated when we call the get_current_status method
    state_id: str = field(default=-1)
    assigned_id: str = field(default=-1)
    # The below keys are populated when we call the get_batch_meta method
    year: str = field(default=None)
    plan: str = field(default=None)
    type: str = field(default=None)

    def add_record_content_ids(self, record_content: list):
        """Validate and add all ocr page id's"""
        validated_medical_record_ids = validate_list_of_record_content_id(record_content)
        self.record_content += validated_medical_record_ids

    def update_comment(self, comment):
        """Update comment on MedicalRecord"""
        self.comment = comment

    def get_current_status(self):
        """Get Current Status of MedicalRecord"""
        current_medical_record_status = get_current_medical_record_status_by_medical_record_id(
            self._id
        )
        self.state_id = current_medical_record_status.state
        self.assigned_id = current_medical_record_status.assignee
        return self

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


def generate_medical_record(
    _id: str,
    medical_record_name: str,
    s3_url: str,
    batch_id: str,
    record_content: list,
    **kwargs,
) -> MedicalRecord:
    """Generate a Medical Record

    Args:
        _id: data base id for a medical record
        medical_record_name: Human readable name
        s3_url: link to s3 url
        batch_id: database id for parent batch
        record_content: list of id's for ocr pages

    Returns:
        MedicalRecord
    """
    total_pages = 0
    if record_content:
        total_pages = len(record_content)

    return MedicalRecord(
        _id=_id,
        medical_record_name=medical_record_name,
        s3_url=s3_url,
        batch_id=batch_id,
        record_content=record_content,
        total_pages=total_pages,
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


def create_medical_record(
    medical_record_name: str,
    s3_url: str,
    batch_id: str,
) -> dict:
    """Create a MedicalRecord

    Create a MedicalRecord for given record_content.

    Args:
        medical_record_name: Human readable MedicalRecord identifier
        s3_url: link to s3 contain
        batch_id: database id for parent Batch

    Returns:
        MedicalRecord as dict.
    """
    from v2.batch.service import get_batch_by_id, update_batch
    batch = get_batch_by_id(batch_id)
    validated_batch_id = batch._id

    medical_record_id = add_medical_record(
        medical_record_name=medical_record_name,
        s3_url=s3_url,
        batch_id=validated_batch_id,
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

    raise Exception(f'unable to find medical_record_id with id:{medical_record_id} after creation')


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
        raise Exception(f"MedicalRecord id:{medical_record_id} does not exist")

    medical_record = generate_medical_record(
        **medical_record_raw
    )

    if get_status:
        medical_record.get_current_status()

    if get_batch_meta:
        medical_record.get_batch_meta()

    if return_raw:
        return asdict(medical_record)

    return medical_record


def update_medical_record_by_id(
    medical_record_id: str,
    comment: str = None,
    record_content: list = None
) -> dict:
    """Update MedicalRecord by id

    Args:
        medical_record_id: MedicalRecord id
        comment: comment for medical record
        record_content: list of ocr pag ids

    Returns:
        MedicalRecord id
    """
    medical_record = get_medical_record_by_id(
        medical_record_id
    ).get_current_status()

    if record_content:
        medical_record.add_record_content_ids(record_content)

    if comment:
        medical_record.update_comment(comment)

    updated_medical_record = update_medical_record(medical_record)

    return asdict(updated_medical_record)


def update_medical_record(medical_record) -> MedicalRecord:
    """Update MedicalRecord

    Returns:
        Updated MedicalRecord
    """
    raw_medical_record = asdict(medical_record)
    medical_record_id = update_medical_record_dao(raw_medical_record)

    if medical_record_id:
        return get_medical_record_by_id(medical_record_id)

    raise Exception(f"MedicalRecord Id:{raw_medical_record[MONGO_ID]} was not updated")


def get_medical_records_by_batch_id_with_status(batch_id: str) -> List[MedicalRecord]:
    """Get all MedicalRecords by Batch id

    Args:
        batch_id: Batch database id

    Returns:
        MedicalRecord list
    """
    raw_medical_records = get_medical_records_by_batch_id(batch_id)

    medical_records_with_status = [
        generate_medical_record(**raw_medical_record).get_current_status()
        for raw_medical_record in raw_medical_records
    ]

    return medical_records_with_status


def get_medical_record_batch_meta_data_by_medical_record(
        medical_record: MedicalRecord
) -> (str, str, str):
    """Get the Batch the MedicalRecord is related too by Batch id

    Args:
        medical_record: MedicalRecord Object

    Returns:
        year, plan, type
    """
    from v2.batch.service import get_batch_by_id

    batch_id = medical_record.batch_id

    batch = get_batch_by_id(batch_id)

    plan = batch.plan
    _type = batch.type
    year = batch.year

    return year, plan, _type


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

    medical_record_v2_logger.info(f"NEW AWS_ACCESS_KEY: {app.config['AWS_ACCESS_KEY']}")
    medical_record_v2_logger.info(f"NEW AWS_SECRET_KEY:  {app.config['AWS_SECRET_KEY']}")

    medical_record_v2_logger.info(f"AWS_S3_CREDS: {AWS_S3_CREDS}")
    medical_record_v2_logger.info(f"AWS_ACCESS_KEY {Config.AWS_ACCESS_KEY}")
    medical_record_v2_logger.info(f"AWS_SECRET_KEY {Config.AWS_SECRET_KEY}")
    s3_client = boto3.client('s3', **AWS_S3_CREDS)
    try:
        response = s3_client.generate_presigned_url('get_object',
                                                    Params={'Bucket': bucket_name,
                                                            'Key': object_name},
                                                    ExpiresIn=Config.S3_SIGNED_URL_EXPIRATION)
    except ClientError as e:
        medical_record_v2_logger.error(e)
        return None

    # The response contains the presigned URL
    return response


def get_medical_record_pdf(medical_record_id: str) -> dict:
    """Get medical record pdf data.

    Args:
        medical_record_id: MedicalRecord Id

    Returns:
        pdf data
    """
    from patient.views import get_bucket_and_key, check_if_file_exist_in_s3, get_aws_signed_url
    medical_record = get_medical_record_by_id(medical_record_id)
    s3_url = medical_record.s3_url

    # logic copied from patient.views.signed_url
    s3_bucket, s3_key, _ = get_bucket_and_key(s3_url)
    return create_presigned_url(s3_bucket, s3_key)
