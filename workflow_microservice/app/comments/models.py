# -*- coding: utf-8 -*-
"""app.comments.models.py

This module performs data CRUD base operations for the comments collection.
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from bson.objectid import ObjectId
from manage import microservice_db as db
from app.models import DAOAbstract, models_wrapper
from app.comments import constants as comments_const
from logger import BaseLogger

logger = BaseLogger('Comments Models')


@dataclass
class CommentDAO(DAOAbstract):
    """CommentDAO Object"""
    medical_record_id: ObjectId
    comment: str
    user_id: ObjectId = field(default=None)
    type: str = field(default=None)
    time_stamp: datetime = field(default=None)
    _id: ObjectId = field(default=None)


def generate_comment_dao(
        medical_record_id: str or ObjectId,
        comment: str,
        user_id: str or ObjectId = field(default=None),
        type: str = field(default=None),
        time_stamp: datetime = field(default=None),
) -> CommentDAO:
    """Generate an instance of a Comment data class"""
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)
    return CommentDAO(
        medical_record_id=ObjectId(medical_record_id),
        user_id=ObjectId(user_id),
        comment=comment,
        type=type,
        time_stamp=time_stamp,
    )


@models_wrapper(
    logger=logger,
    msg='Add Comment',
    details=['medical_record_id', 'comment', 'user_id', 'type']
)
def add_comment_dao(
        medical_record_id: str,
        comment: str,
        user_id: str = None,
        type: str = None,
        time_stamp: datetime = None,
) -> str:
    """
    Add comment to the Comments collection

    Args:
        medical_record_id: Medical Record id
        comment: User Entered comment
        user_id: User Id = None
        type: attestation type default = None
        time_stamp: timestamp of when comment was created.

    Returns:
        Comment id
    """
    comment_raw = generate_comment_dao(
        medical_record_id=medical_record_id,
        user_id=user_id,
        comment=comment,
        type=type,
        time_stamp=time_stamp,
    ).as_dao_dic()
    comment_entry = db[comments_const.COMMENTS_COLLECTION].insert_one(comment_raw)
    return str(comment_entry.inserted_id)
