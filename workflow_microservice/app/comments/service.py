# -*- coding: utf-8 -*-
"""app.comments.service.py

This module contains the business logic for comments.
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from logger import BaseLogger
from app.comments.models import add_comment_dao
from app.service import service_wrapper

logger = BaseLogger('Comments Service')

@dataclass
class Comment:
    """Comment Object"""
    medical_record_id: str
    comment: str
    user_id: str = field(default=None)
    type: str = field(default=None)
    time_stamp: datetime = field(default=None)


def generate_comment(
        medical_record_id: str,
        comment: str,
        user_id: str = None,
        type: str = None,
        time_stamp: datetime = None
) -> Comment:
    """Generates Comment"""
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)
    return Comment(
        medical_record_id=medical_record_id,
        user_id=user_id,
        comment=comment,
        type=type,
        time_stamp=time_stamp
    )


@service_wrapper(
    logger=logger,
    msg='Save Comment',
    details=['medical_record_id', 'comment', 'user_id', 'comment_type']
)
def save_comment(
        medical_record_id: str,
        comment: str,
        user_id: str = None,
        comment_type: str = None,
) -> str:
    """
    Create a Comment.
    Add Comment to Medical Record.

    Args:
       medical_record_id: MedicalRecord id
       comment: User Entered comment
       user_id: User id default = None
       comment_type: attestation type default = None

    Returns:
       Comment id
    """
    from app.medical_record.service import get_medical_record_by_id, update_medical_record

    medical_record = get_medical_record_by_id(medical_record_id)

    comment = Comment(
        medical_record_id=medical_record_id,
        user_id=user_id,
        comment=comment,
        type=comment_type,
    )

    comment_id = add_comment(comment)

    # update comment on medical record
    medical_record.update_comment(comment)
    update_medical_record(medical_record)
    return comment_id


@service_wrapper(logger=logger, msg='Add Comment', details=['comment.medical_record_id', 'comment.user_id'])
def add_comment(
        comment: Comment
) -> str:
    """
    Create a Comment.

    Args:
        comment: Comment

    Returns:
        Comment id
    """
    comment_raw = asdict(comment)
    comment_id = add_comment_dao(**comment_raw)

    if comment_id:
        return comment_id

    msg = f'unable to create comment for medical record: {comment.medical_record_id}'
    logger.exception(msg)
    raise Exception(msg)
