# -*- coding: utf-8 -*-
"""v2.batch.service.py

This module contains the business logic for Batches
"""
from dataclasses import dataclass, field, asdict
from functools import reduce
from typing import List, Generator
from typing import List
from datetime import datetime, timedelta, timezone
from marshmallow import ValidationError

from app.service import service_wrapper
from logger import BaseLogger
from app.batch.models import (
    get_batch_dao_by_id,
    add_batch,
    get_all_batches_daos,
    update_batch_dao,
    is_valid_batch_id,
    get_batches_by_batch_status_ids,
    get_batch_total_page_count,
    get_batch_training_data_dao,
)
from app.batch_status.service import (
    get_batch_status_by_batch_id, get_batch_statuses_by_workflow_id,
)
from app.errors import EntityNotFound
from app.medical_record.service import validate_list_of_medical_record_id, get_medical_records_by_batch_id_with_status, get_medical_record_by_id
from app.models import MONGO_ID
from app import passthrough
from apscheduler.schedulers.background import BackgroundScheduler

from app.utils.aws_utils.s3_utils import upload_generator_to_s3
from app.utils.mongodb_utils.move_data_to_history import move_current_data_to_history
from app.workflow.constants import VALID_WORKFLOW_STATUS, VALID_VR_VALIDATION_STATUS, VALID_FINAL_REVIEW_STATUS
from app.workflow.models import workflow_id_from_workflow_collection
from app.workflow.views import get_map_of_workflows, get_status_filter_from_status
from config import Config
from constants import SUBMITTED_BATCH_RETENTION_DAYS

logger = BaseLogger('Batch Service')

@dataclass
class Batch:
    """Batch DAO Object"""
    _id: str
    plan: str
    priority: str
    customer: str
    provider: str
    year: int
    medical_records: list = field(default_factory=list)
    total_charts: int = field(default=0)
    total_pages: int = field(default=0)
    type: str = field(default='')
    batch_name: str = field(default='client_plan_customer_model')
    metadata: dict = field(default_factory=dict)
    time_stamp: datetime = field(default=None)
    # populated from the Batch status collection
    state_id: str = field(default=-1)

    def add_medical_records(self, medical_record_ids):
        """Validate and add all medical record id's"""
        validated_medical_record_ids = validate_list_of_medical_record_id(medical_record_ids)
        self.medical_records += validated_medical_record_ids

    def update_priority(self, priority):
        """Update priority on Batch"""
        self.priority = priority

    def update_metadata(self, metadata):
        """Update metadata on Batch"""
        self.metadata = metadata


@service_wrapper(logger=logger, msg='Get Current Batch Status', details=['batch_id'])
def get_current_status(batch_id):
    """Get Current Status of Batch"""
    try:
        current_batch_status = get_batch_status_by_batch_id(
            batch_id,
            return_raw=True,
            raise_exception=False
        )
    except:
        current_batch_status = None

    if current_batch_status is None:
        from app.workflow.models import workflow_id_from_workflow_collection
        return workflow_id_from_workflow_collection("New")["_id"]
    else:
        return current_batch_status['state_history'][0]['state']


@service_wrapper(
    logger=logger,
    msg='Generate Batch',
    details=['year', 'plan', 'provider', 'customer', 'priority', '_id']
)
def generate_batch(
    year: int,
    plan: str,
    provider: str,
    customer: str,
    priority: str,
    _id: str,
    batch_name: str = None,
    state_id: str = None,
    type: str = None,
    medical_records: list = None,
    metadata: dict = None,
    time_stamp: datetime = None
):
    """Generate Batch

    Args:
        year: plan year for batch
        plan: medical plan
        type: defaults to none plan type HCC, HXCC
        provider: customers customer
        customer: our customer
        priority: enum for priority values
        batch_name: Human readable batch identifier
        _id: database id
        medical_records: list of MedicalRecord ids
        state_id: current state for Batch
        metadata: pdf metadata
        time_stamp: batch generated utc datetime

    Returns:
        Batch
    """
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)

    total_charts = 0 if not medical_records else len(medical_records)
    total_pages = 0 if not _id else get_batch_total_page_count(_id)

    if batch_name is None:
        batch_name = generate_batch_name(
            customer=customer,
            plan=plan,
            provider=provider,
            year=year,
            priority=priority,
            time_stamp=time_stamp
        )

    if state_id is None:
        state_id = get_current_status(_id)

    return Batch(
        year=year,
        plan=plan,
        provider=provider,
        customer=customer,
        priority=priority,
        batch_name=batch_name,
        state_id=state_id,
        _id=_id,
        type=type or '',
        medical_records=medical_records,
        total_charts=total_charts,
        total_pages=total_pages,
        metadata=metadata,
        time_stamp=time_stamp
    )


def generate_batch_name(
        customer: str,
        plan: str,
        provider: str,
        year: int,
        priority: str,
        time_stamp: datetime
) -> str:
    """derives batch name from other attributes"""
    batch_datetime_str = time_stamp.strftime("%Y%m%d_%H%M")
    batch_name = f"{customer}_{plan}_{provider}_{year}_{priority}_{batch_datetime_str}"
    return batch_name


@service_wrapper(
    logger=logger,
    msg='Create Batch',
    details=['year', 'plan', 'provider', 'customer']
)
def create_batch(
    year: int,
    plan: str,
    provider: str,
    customer: str,
    type: str = None,
    priority: str = 'Low',
    time_stamp: datetime = None
) -> dict:
    """Create a batch

    Create a Batch using `client_plan_customer_model` as batch_name.

    Args:
        year: plan year for batch
        plan: type
        provider: customers customer
        customer: our customer
        type: defaults to none plan type HCC, HXCC
        priority: defaults to Low if not provided
        time_stamp: UTC datetime of batch

    Returns:
        dict - representation of a Batch
    """
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)

    from app.workflow.models import workflow_id_from_workflow_collection
    from app.batch_status.service import add_or_update_batch_status
    workflow_id_from_workflow_collection, add_or_update_batch_status = \
        passthrough(workflow_id_from_workflow_collection, add_or_update_batch_status)

    batch_name = generate_batch_name(
        customer=customer,
        plan=plan,
        provider=provider,
        year=year,
        priority=priority,
        time_stamp=time_stamp
    )

    batch_id = add_batch(
        year,
        plan,
        provider,
        customer,
        priority,
        type=type,
        batch_name=batch_name,
        time_stamp=time_stamp
    )

    if batch_id:
        new_workflow_status_id = workflow_id_from_workflow_collection("New")["_id"]
        add_or_update_batch_status(new_workflow_status_id, batch_id)
        batch = get_batch_by_id(batch_id, return_raw=True)
        return batch

    raise EntityNotFound(f'unable to find batch with id:{batch_id} after creation')


@service_wrapper(logger=logger, msg='Get Batch By Id', details=['batch_id'])
def get_batch_by_id(batch_id: str, return_raw: bool = False) -> Batch or dict:
    """Get batch by id

    TODO: update get batch by id to return str id and not Object IDS

    Args:
        batch_id: Batch id
        return_raw: return Batch as dic

    Returns:
        Batch
    """
    batch_raw = get_batch_dao_by_id(batch_id)
    if not batch_raw:
        raise EntityNotFound(f"batch id: {batch_id} does not exist")

    batch = generate_batch(**batch_raw)
    if return_raw:
        return asdict(batch)

    return batch


@service_wrapper(logger=logger, msg='Get All Batches')
def get_all_batches(pagination: dict = None) -> (list, dict):
    """Get all batches

    Returns:
        List of Batches as dicts as well as pagination response
    """
    batches, pagination_resp = get_all_batches_daos(pagination=pagination)
    list_of_batches = [asdict(generate_batch(**raw)) for raw in batches]

    return list_of_batches, pagination_resp


@service_wrapper(logger=logger, msg='Update Batch By Id', details=['batch_id', 'priority'])
def update_batch_by_batch_id(
    batch_id,
    priority=None,
    medical_records=None,
    metadata=None
) -> list:
    """
    Update Batch by Batch id

    Args:
        batch_id: Batch Id
        priority: default None or High, Medium, Low to represent priority
        medical_records: list of MedicalRecord ids
        metadata: dict of pdf metadata

    Returns:

    """
    batch = get_batch_by_id(batch_id)

    if medical_records:
        batch.add_medical_records(medical_records)

    if priority:
        batch.update_priority(priority)

    if metadata:
        batch.update_metadata(metadata)

    batch_id = update_batch_dao(asdict(batch))

    return get_batch_by_id(batch_id, True)


@service_wrapper(logger=logger, msg='Update Batch', details=['batch._id'])
def update_batch(batch: Batch) -> Batch:
    """Update Batch

    Returns:
        Updated Batch
    """
    raw_batch = asdict(batch)
    batch_id = update_batch_dao(raw_batch)

    if batch_id:
        return get_batch_by_id(batch_id)

    raise Exception(f"Batch Id:{raw_batch[MONGO_ID]} was not updated")


@service_wrapper(logger=logger, msg='Validate Batch Id', details=['batch_id'])
def validate_batch_id(batch_id: str, raise_exception=False) -> bool:
    """Validate a Batch id

    Args:
        batch_id: Database id
        raise_exception: Defaults to None.
            If True will raise a ValidationError.

    Returns:
        True if batch_id is found in the Data base
    """
    return is_valid_batch_id(batch_id, raise_exception)


@service_wrapper(logger=logger, msg='Get Medical Records', details=['batch_id', 'status'])
def get_medical_records(
        batch_id: str,
        status: str = None,
        pagination: dict = None,
        query: dict = None,
) -> (list, dict):
    """Get MedicalRecords for given Batch Id

    Args:
        query: query
        pagination: pagination
        status: status
        batch_id: data base id for a Batch

    Returns:
        list of all MedicalRecords and pagination response
    """
    validated_batch_id = (
        batch_id
        if validate_batch_id(batch_id, True)
        else None
    )

    status_filter = None
    if status is not None:
        status_filter = get_status_filter_from_status(status)

    raw_medical_records, pagination_resp = get_medical_records_by_batch_id_with_status(
        validated_batch_id,
        status_filter,
        pagination,
        query,
    )

    validated_medical_records = [
        asdict(medical_record)
        for medical_record in raw_medical_records
    ]

    return validated_medical_records, pagination_resp


@service_wrapper(logger=logger, msg='Get Batches By Workflow Status Id', details=['workflow_id'])
def get_batches_by_workflow_status_id(workflow_id: str) -> list:
    """Get Batches by its current Workflow Status id.

    Args:
        workflow_id: Workflow Status Id

    Returns:
        Batches
    """
    from app.workflow.models import validate_workflow_id

    valid_work_flow_id = (
        workflow_id
        if validate_workflow_id(workflow_id)
        else False
    )

    if not valid_work_flow_id:
        raise EntityNotFound(f"Workflow id:{workflow_id} does not exist")

    raw_batches = get_batches_by_batch_status_ids(valid_work_flow_id)

    return [asdict(generate_batch(**batch)) for batch in raw_batches]



@service_wrapper(logger=logger, msg='Update Batch Status For Completed Medical Records', level='info', throw=False)
def update_batch_status_for_completed_medical_records():
    """Update batch status for completed medical records"""
    from app.workflow.models import workflow_id_from_workflow_collection
    from app.batch_status.service import add_or_update_batch_status
    from app.reporting.service import create_batch_reports_if_not_present
    from app.batch.models import (
        get_batches_for_newly_completed_medical_records
    )
    (workflow_id_from_workflow_collection,
     add_or_update_batch_status,
     get_batches_for_newly_completed_medical_records,
     create_batch_reports_if_not_present) \
        = passthrough\
    (workflow_id_from_workflow_collection,
     add_or_update_batch_status,
     get_batches_for_newly_completed_medical_records,
     create_batch_reports_if_not_present)
    complete_workflow_status_id = str(workflow_id_from_workflow_collection("Complete")["_id"])
    rejected_workflow_status_id = str(workflow_id_from_workflow_collection("Rejected")["_id"])
    # get Batches IDs with newly completed Medical Records
    new_completed_batches = get_batches_for_newly_completed_medical_records(
        complete_workflow_status_id,
        rejected_workflow_status_id
    )
    for batch in new_completed_batches:
        # call method to ensure we have all output reports for completed batch
        try:
            # create batch reports is not present, update batch to complete, and upload batch training data
            create_batch_reports_if_not_present(batch_id=str(batch['_id']))
            add_or_update_batch_status(complete_workflow_status_id, str(batch['_id']))
            upload_batch_training_data(batch_name=batch['batch_name'])
        except Exception as e:
            logger.critical(
                'Failed to Create Missing Batch Reports and/or Update Batch Status and/or upload training data',
                {
                    'error': str(e),
                    'batch_id': str(batch.get('_id'))
                }
            )


def schedule_job_to_update_batch_status_for_completed_medical_records():
    '''Scheduler job to update batch status for completed medical records'''
    sched = BackgroundScheduler()
    sched.add_job(update_batch_status_for_completed_medical_records, 'interval', minutes=60)
    sched.start()


@service_wrapper(logger=logger, msg='Move Batch Data to History For Submitted Batches', level='info', throw=False)
def move_batch_data_to_history_for_submitted_batches():
    """Move Batch Data To History For Submitted Batches"""
    # get 'Submitted' batches
    submitted_workflow_id = workflow_id_from_workflow_collection('Submitted')[MONGO_ID]
    batch_statuses = get_batch_statuses_by_workflow_id(submitted_workflow_id)
    # filter batches for older than retention period
    last_retention_datetime = datetime.now(tz=timezone.utc) - timedelta(days=SUBMITTED_BATCH_RETENTION_DAYS)
    history_batch_ids = [
        bs.batch_id
        for bs in batch_statuses
        if bs.state_history[0].time_stamp.replace(tzinfo=timezone.utc) < last_retention_datetime
    ]
    # sequentially move batches to history
    logger.info(f"Found {len(history_batch_ids)} batches to move to History")
    for batch_id in history_batch_ids:
        try:
            logger.info("Starting to moving batch data for submitted batch", {batch_id: batch_id})
            move_current_data_to_history(batch_id=batch_id)
            logger.info("Finished moving batch data for submitted batch batch", {batch_id: batch_id})
        except Exception as e:
            logger.critical('Failed to Move Batch Data To History For Batch Id', {
                'error': str(e),
                'batch_id': batch_id
            })



def schedule_job_to_move_batch_data_to_history_for_submitted_batches():
    """Scheduler job to move batch data to history for submitted batches"""
    sched = BackgroundScheduler()
    sched.add_job(move_batch_data_to_history_for_submitted_batches, 'cron',
        day_of_week='mon-sun', hour=0, minute=30, jitter=300)
    sched.start()


@service_wrapper(logger=logger, msg='Get Batches For Report', details=['report_type', 'status'])
def get_batches_for_report(report_type: str, status: str = None) -> List[dict]:
    """Get all Batches for report type

    1) if report type is 'output'
        i) status must be present.
        ii) generate all batches with a status of the provided status field

    2) if report type is 'reject'
        generate all batches with a status of not in `New` or `Submitted`

    Args:
        report_type: string to fetch report type based off
        status: default none unless report type is output then this value must be present.

    Returns:
        dict
    """
    from app.workflow.models import workflow_id_from_workflow_collection
    (workflow_id_from_workflow_collection) \
        = passthrough \
    (workflow_id_from_workflow_collection)

    complete_id = str(workflow_id_from_workflow_collection("Complete")["_id"])
    in_progress = str(workflow_id_from_workflow_collection("In Progress")["_id"])
    workflow_ids = [complete_id]

    batches = None
    if report_type == 'output':
        status_as_id = workflow_id_from_workflow_collection(status)["_id"]

        if not status_as_id:
            logger.error('Failed to Get all Batches for report type: status Id not found', {
                'report_type': report_type,
                'status': status
            })
            raise ValidationError(f'status is required when generating an output report')

        batches = get_batches_by_batch_status_ids([status_as_id])
    elif report_type == 'reject':
        workflow_ids.append(in_progress)
        batches = get_batches_by_batch_status_ids(workflow_ids)

    return [asdict(generate_batch(**batch)) for batch in batches]


@service_wrapper(logger=logger, msg='Upload Batch Training Data', details=['batch_id', 'batch_name'], level='info')
def upload_batch_training_data(batch_id: str = None, batch_name: str = None) -> str:
    """Get batch training data

    Args:
        batch_id:
        batch_name:

    Returns:
        Generator
    """
    batch_training_data = get_batch_training_data_dao(batch_id=batch_id, batch_name=batch_name)
    # upload to S3
    if not batch_name:
        batch_name = get_batch_dao_by_id(batch_id)['batch_name']
    upload_generator_to_s3(
        s3_bucket=Config.AWS_ENVIRONMENT_BUCKET,
        s3_key=f'training_data/{batch_name}.json',
        gen_obj=batch_training_data,
        transform_type='ds-data-transform'
    )
    return f's3://{Config.AWS_ENVIRONMENT_BUCKET}/training_data/{batch_name}.json'
