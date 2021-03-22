from dataclasses import dataclass, field, asdict
from typing import List, TypeVar, Type
from datetime import datetime
from v2.label_position import constants as lp_const
from v2.errors import EntityNotFound
from v2.label_position.models import (
    get_label_positions_dao, add_label_position_dao,
    update_label_position_dao
)
from v2.label_position import label_position_v2_logger
from bson import ObjectId

T = TypeVar('T')


@dataclass
class LabelPositionLocation:
    """Encounter Label Location Object"""
    page_id: str
    start_idx: int
    end_idx: int
    value: str = field(default='')
    deleted: bool = field(default=False)
    time_stamp: datetime = field(default=datetime.utcnow())


@dataclass
class LabelPosition:
    """Encounter Label Object"""
    encounter_id: str
    label_id: str
    service: str
    locations: List[LabelPositionLocation] = field(default_factory=[])
    is_valid: str = field(default=None)
    deleted: bool = field(default=False)
    boundary: str = field(default=None)
    time_stamp: datetime = field(default=datetime.utcnow())
    _id: str = field(default=None)


@dataclass
class LabelPositionBoundary:
    """LabelPositionBoundary Object"""
    start_page: LabelPosition
    end_page: LabelPosition


def generate_label_position(
    encounter_id: str,
    label_id: str,
    service: str,
    locations: List[dict] = None,
    is_valid: str = None,
    deleted: bool = None,
    boundary: str = None,
    time_stamp: datetime = datetime.utcnow(),
    _id: str = None,
) -> LabelPosition:
    """Generates LabelPositions and nested Locations"""
    if not locations:
        locations = []
    return LabelPosition(
        encounter_id=str(encounter_id),
        label_id=str(label_id),
        service=service,
        locations=[generate_label_position_location(**location) for location in locations],
        is_valid=is_valid,
        deleted=deleted,
        boundary=boundary,
        time_stamp=time_stamp,
        _id=str(_id)
    )


def generate_label_position_location(
    page_id: str or ObjectId,
    start_idx: int,
    end_idx: int,
    **kwargs
) -> LabelPositionLocation:
    """Generate an instance of a LabelLocation class"""
    return LabelPositionLocation(
        page_id=str(page_id),
        start_idx=start_idx,
        end_idx=end_idx,
        **kwargs
    )


def get_label_positions(
    encounter_id: str,
    label_id: str = None,
    service: str = None,
    is_valid: str = None,
    deleted: bool = None,
    boundary: bool = None
) -> List[LabelPosition]:
    """
    Get LabelPositions from DAO
    Args:
        encounter_id: str
        label_id: str (default None)
        service: str (default None)
        is_valid: str (default None)
        deleted: bool (default None)
        boundary: bool (default None) (whether to only include boundaries)
    Returns:
        List[LabelPosition]
    """
    label_positions_raw = get_label_positions_dao(
        encounter_id=encounter_id,
        label_id=label_id,
        service=service,
        is_valid=is_valid,
        deleted=deleted,
        boundary=boundary
    )
    label_positions = [generate_label_position(**lpr) for lpr in label_positions_raw]
    return label_positions


def get_label_position(
    encounter_id: str,
    label_id: str = None,
    service: str = None,
    is_valid: str = None,
    deleted: bool = None,
    boundary: bool = None,
    raise_exception: bool = True
) -> LabelPosition or None:
    """
    Get single LabelPosition from DAO
    Args:
        encounter_id: str
        label_id: str (default None)
        service: str (default None)
        is_valid: str (default None)
        deleted: bool (default None)
        boundary: bool (default None) (whether to only include boundaries)
        raise_exception: bool whether to raise exception if no doc found
    Returns:
        List[LabelPosition] or None
    """
    label_positions = get_label_positions(
        encounter_id=encounter_id,
        label_id=label_id,
        service=service,
        is_valid=is_valid,
        deleted=deleted,
        boundary=boundary
    )
    if len(label_positions) == 0:
        if raise_exception:
            raise EntityNotFound(f'label_id: {label_id} does not exist for encounter: {encounter_id}')
        else:
            return None
    else:
        return label_positions[0]


def get_labels_positions_boundary(
    encounter_id: str,
    raise_exception: bool = True
) -> LabelPositionBoundary or None:
    """
    Get LabelPositionBoundary from DB
    Args:
        encounter_id: str
        raise_exception: bool whether to raise exception if no doc found
    Returns:
        List[LabelPosition] or None
    """
    label_positions = get_label_positions(encounter_id=encounter_id, boundary=True)
    try:
        start_page = next(filter(lambda lp: lp.boundary == lp_const.BOUNDARY_START ,label_positions))
        end_page = next(filter(lambda lp: lp.boundary == lp_const.BOUNDARY_END, label_positions))
        return LabelPositionBoundary(
            start_page=generate_label_position(**asdict(start_page)),
            end_page=generate_label_position(**asdict(end_page))
        )
    except Exception as e:
        ex_msg = f"Unable to get Label location position for encounter id {encounter_id}:\n" + str(e)
        label_position_v2_logger.exception(ex_msg)
        if raise_exception:
            raise Exception(ex_msg)
        else:
            return None


def get_positions_page_id(
    encounter_id: str
) -> (str,str):
    """
    Gets the start and end page_ids for an encounter
    Args:
        encounter_id: an encounter ID
    Returns:
        string tuple representing start and end page_ids for encounter
    """
    label_position_boundary = get_labels_positions_boundary(encounter_id)
    start_page_id = label_position_boundary.start_page.locations[0].page_id
    end_page_id = label_position_boundary.end_page.locations[0].page_id
    return start_page_id,end_page_id


def add_label_position(
    label_position: LabelPosition
) -> str:
    """
    Create a LabelPosition
    Args:
        label_position: the LabelPosition object to insert
    Returns:
        inserted ID
    """
    try:
        label_position_dict = asdict(label_position)
        label_position_id = add_label_position_dao(**label_position_dict)
        return label_position_id
    except Exception as e:
        ex_msg = f"Unable to add label position for encounter_id {label_position.encounter_id} and label_id" \
                 f" {label_position.label_id}:\n {str(e)}"
        label_position_v2_logger.exception(ex_msg)
        raise Exception(ex_msg)


def update_label_position(
    label_position: LabelPosition
) -> str:
    """
    Update a LabelPosition
    Args:
        label_position: the LabelPosition object to update
    Returns:
        inserted ID
    """
    try:
        label_position_dict = asdict(label_position)
        label_position_id = update_label_position_dao(**label_position_dict)
        return label_position_id
    except Exception as e:
        label_position_v2_logger.exception(f"Unable to update label postition for "
            f"encounter_id {label_position.encounter_id} and label_id {label_position.label_id}:\n {str(e)}")
        raise Exception(e)


def add_label_positions(
    label_positions: List[LabelPosition]
) -> List[str] or None:
    """
    Create multiple LabelPositions
    Args:
        label_positions: the LabelPosition objects to insert
    Returns:
        inserted IDs
    """
    added_label_position_ids = []
    for label_position in label_positions:
        inserted_id = add_label_position(label_position)
        added_label_position_ids.append(inserted_id)
    return added_label_position_ids



