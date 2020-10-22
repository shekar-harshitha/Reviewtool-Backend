# -*- coding: utf-8 -*-
"""v2.batche.service.py

This module contains the business logic for Batches
"""
from dataclasses import dataclass, field, asdict

from v2.batch.models import get_batch_dao_by_id, add_batch, get_all_batches_daos, update_batch
from v2.medical_record.models import is_valid_medical_record_id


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
    batch_name: str = field(default='client_plan_customer_model')

    def add_medical_records(self, medical_record_ids):
        """Validate and add all medical record id's"""
        validated_medical_record_ids = validated_medical_record_id(medical_record_ids)
        self.medical_records += validated_medical_record_ids

    def update_priority(self, priority):
        """Update priority on Batch"""
        self.priority = priority


def generate_batch(
    year: int,
    plan: str,
    provider: str,
    customer: str,
    priority: str,
    batch_name: str,
    _id: str,
    medical_records: list = None,
):
    """Generate Batch

    Args:
        year: plan year for batch
        plan: type
        provider: customers customer
        customer: our customer
        priority: enum for priority values
        batch_name: Human readable batch identifier
        _id: database id
        medical_records: list of MedicalRecord ids

    Returns:
        Batch
    """
    return Batch(
        year=year,
        plan=plan,
        provider=provider,
        customer=customer,
        priority=priority,
        batch_name=batch_name,
        _id=_id,
        medical_records=medical_records,
    )


def validated_medical_record_id(medical_record_ids) -> list:
    """Validates a list of medical record ids

    Args:
        medical_record_ids:

    Returns:
        List of validated medical record ids
    """
    return [_id for _id in medical_record_ids if is_valid_medical_record_id(_id, True)]


def create_batch(
    year,
    plan,
    provider,
    customer,
    priority=None,
    medical_records=None,
) -> dict:
    """Create a batch

    Create a batch for given MedicalRecordIds.

    Generate a batch name using the following naming convention.
    client_plan_customer_model

    Args:
        year: plan year for batch
        plan: type
        provider: customers customer
        customer: our customer
        priority: enum for priority values
        medical_records: default None or List of MedicalRecordIds

    Returns:
        dict - representation of a Batch
    """
    validated_medical_record_ids = validated_medical_record_id(medical_records)

    batch_name = f"{customer}_{plan}_{provider}_{year}"

    batch_id = add_batch(
        year,
        plan,
        provider,
        customer,
        priority,
        batch_name=batch_name,
        medical_records=validated_medical_record_ids,
    )

    if batch_id:
        batch = get_batch_by_id(batch_id, return_raw=True)
        return batch

    raise Exception('unable to find batch after creation')


def get_batch_by_id(_id: str, return_raw: bool = False) -> Batch or dict:
    """Get batch by id

    Args:
        _id: Batch id
        return_raw: return Batch as dic

    Returns:
        Batch
    """
    batch_raw = get_batch_dao_by_id(_id)
    if not batch_raw:
        raise Exception(f"batch id: {_id} does not exist")

    batch = generate_batch(**batch_raw)
    if return_raw:
        return asdict(batch)

    return batch


def get_all_batches() -> list:
    """Get all batches

    Returns:
        List of Batches as dicts
    """
    batches = get_all_batches_daos()
    list_of_batches = [asdict(generate_batch(**raw)) for raw in batches]

    return list_of_batches


def update_batch_by_batch_id(
    batch_id,
    priority=None,
    medical_records=None
) -> list:
    """
    Update Batch by Batch id

    Args:
        batch_id: Batch Id
        priority: default None or High, Medium, Low to represent priority
        medical_records: list of MedicalRecord ids

    Returns:

    """

    batch = get_batch_by_id(batch_id)

    if medical_records:
        batch.add_medical_records(medical_records)

    if priority:
        batch.update_priority(priority)

    batch_id = update_batch(
        batch=asdict(batch)
    )

    return get_batch_by_id(batch_id, True)
