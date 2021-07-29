from dataclasses import dataclass, field, asdict
from typing import List, TypeVar, Type
from datetime import datetime, timezone

from app.service import service_wrapper
from logger import BaseLogger
from app.attestation.service import delete_icd_label_attestation
from app.label.service import Label, generate_label
from app.label_position import constants as lp_const
from app.errors import EntityNotFound
from app.label_position.models import (
    get_label_positions_dao, add_label_position_dao,
    update_label_position_dao, get_label_positions_by_medical_record_id_dao, get_annotations_by_encounter_id_dao,
    get_annotations_by_medical_record_id_dao
)
from bson import ObjectId

logger = BaseLogger('Label Position Service')


@dataclass
class LabelPositionLocation:
    """LabelPositionLocation Object"""
    page_id: str
    start_idx: int
    end_idx: int
    value: str = field(default='')
    created_by: str = field(default=None)
    deleted: bool = field(default=False)
    time_stamp: datetime = field(default=None)


@dataclass
class LabelPosition:
    """LabelPosition Object"""
    medical_record_id: str
    encounter_id: str
    label_id: str
    service: str
    locations: List[LabelPositionLocation] = field(default_factory=[])
    is_valid: str = field(default=None)
    deleted: bool = field(default=False)
    boundary: str = field(default=None)
    time_stamp: datetime = field(default=None)
    _id: str = field(default=None)
    description: str = field(default=None)
    plan: str = field(default=None)
    cc: str = field(default=None)
    v21: str = field(default=None)
    v22: str = field(default=None)
    v23: str = field(default=None)
    v24: str = field(default=None)
    v05: str = field(default=None)


@dataclass
class LabelPositionWithName(LabelPosition):
    """LabelPositionWithName Object"""
    label_name: str = field(default=None)


@dataclass
class LabelPositionBoundary:
    """LabelPositionBoundary Object"""
    start_page: LabelPosition or Label
    end_page: LabelPosition or Label


def generate_label_position(
    medical_record_id: str,
    encounter_id: str,
    label_id: str,
    service: str,
    locations: List[dict] = None,
    is_valid: str = None,
    deleted: bool = None,
    boundary: str = None,
    time_stamp: datetime = None,
    _id: str = None,
    label_name: str = None,
    description: str = None,
    plan: str = None,
    cc: str = None,
    v21: str = None,
    v22: str = None,
    v23: str = None,
    v24: str = None,
    v05: str = None,
) -> LabelPosition or LabelPositionWithName:
    """Generates LabelPositions and nested Locations"""
    time_stamp = time_stamp if time_stamp is not None else datetime.now(tz=timezone.utc)
    if not locations:
        locations = []
    call_args = {
        'medical_record_id': str(medical_record_id),
        'encounter_id': str(encounter_id),
        'label_id': str(label_id),
        'service': service,
        'locations': [generate_label_position_location(**location) for location in locations],
        'is_valid': is_valid,
        'deleted': deleted,
        'boundary': boundary,
        'time_stamp': time_stamp,
        'description': description,
        'plan': plan,
        'cc': cc,
        'v21': v21,
        'v22': v22,
        'v23': v23,
        'v24': v24,
        'v05': v05,
        '_id': str(_id)
    }
    if label_name is None:
        return LabelPosition(**call_args)
    else:
        call_args['label_name'] = label_name
        return LabelPositionWithName(**call_args)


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


def map_label_position_to_label(label_position: LabelPosition) -> Label:
    """
    Maps LabelPosition object to Label object
    Args:
        label_position:

    Returns:
        Label
    """
    label_locations = [asdict(location) for location in label_position.locations]
    label_locations = [
        {
            'page_id': ll.get('page_id'),
            'start_idx': ll.get('start_idx'),
            'end_idx': ll.get('end_idx'),
            'value': ll.get('value'),
            'created_by': ll.get('created_by'),
            'deleted': ll.get('deleted'),
        } for ll in label_locations]
    label = generate_label(
        label_id=label_position.label_id,
        locations=label_locations,
        is_valid=label_position.is_valid,
        deleted=label_position.deleted
    )
    return label


def map_label_to_label_position(label: Label, **kwargs) -> LabelPosition:
    """
    Maps Label object to LabelPosition object
    Args:
        label:
        **kwargs:

    Returns:
        LabelPosition
    """
    label_position = generate_label_position(
        medical_record_id=kwargs.get('medical_record_id',None),
        encounter_id=kwargs.get('encounter_id',None),
        label_id=label.label_id,
        service=kwargs.get('service',None),
        locations=[asdict(ll) for ll in label.locations],
        is_valid=label.is_valid,
        deleted=label.deleted,
        boundary=kwargs.get('boundary',None)
    )
    return label_position


@service_wrapper(logger=logger, msg='Get Label Positions', details=['encounter_id', 'label_id', 'service', 'is_valid'])
def get_label_positions(
    encounter_id: str,
    label_id: str = None,
    service: str = None,
    is_valid: str = None,
    deleted: bool = None,
    boundary: bool = None,
    exclude_boundary: bool = None,
    include_label_name: bool = False,
    label_name: str = None
) -> List[LabelPosition] or List[LabelPositionWithName]:
    """
    Get LabelPositions from DAO
    Args:
        encounter_id: str
        label_id: str (default None)
        service: str (default None)
        is_valid: str (default None)
        deleted: bool (default None)
        boundary: bool (default None) (whether to only include boundaries)
        exclude_boundary: bool (default None) (whether exclude boundaries)
        include_label_name: bool (default False) (whether to include mapped label name)
        label_name: str (default None)(Note: only valid search if include_label_name set to True)
    Returns:
        List[LabelPosition]
    """
    label_positions_raw = get_label_positions_dao(
        encounter_id=encounter_id,
        label_id=label_id,
        service=service,
        is_valid=is_valid,
        deleted=deleted,
        boundary=boundary,
        exclude_boundary=exclude_boundary,
        include_label_name=include_label_name,
        label_name=label_name
    )
    label_positions = [generate_label_position(**lpr) for lpr in label_positions_raw]
    return label_positions


@service_wrapper(logger=logger, msg='Get Label Position', details=['encounter_id', 'label_id', 'service', 'is_valid'])
def get_label_position(
    encounter_id: str,
    label_id: str = None,
    service: str = None,
    is_valid: str = None,
    deleted: bool = None,
    boundary: bool = None,
    include_label_name: bool = False,
    label_name: str = None,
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
        include_label_name: bool (default None) (whether to include label_name)
        label_name: str (default None)(Note: only valid search if include_label_name set to True)
        raise_exception: bool whether to raise exception if no doc found

    Returns:
        LabelPosition or None
    """
    label_positions = get_label_positions(
        encounter_id=encounter_id,
        label_id=label_id,
        label_name=label_name,
        service=service,
        is_valid=is_valid,
        deleted=deleted,
        boundary=boundary,
        include_label_name=include_label_name
    )
    if len(label_positions) == 0:
        if raise_exception:
            raise EntityNotFound(f'label_id: {label_id} does not exist for encounter: {encounter_id}')
        else:
            return None
    else:
        label_position = label_positions[0]
        return label_position


@service_wrapper(
    logger=logger,
    msg='Get Label Positions by Medical Record Id',
    details=['medical_record_id', 'label_id', 'service', 'is_valid']
)
def get_label_positions_by_medical_record_id(
    medical_record_id: str,
    label_id: str = None,
    service: str = None,
    is_valid: str = None,
    deleted: bool = None,
    boundary: bool = None,
    include_label_name: bool = False
) -> List[LabelPosition] or List[LabelPositionWithName]:
    """
    Get LabelPositions from DAO with label name
    Args:
        medical_record_id: str
        label_id: str (default None)
        service: str (default None)
        is_valid: str (default None)
        deleted: bool (default None)
        boundary: bool (default None) (whether to only include boundaries)
        include_label_name: bool (default False) (whether to include mapped label name)
    Returns:
        List[LabelPositionWithName]
    """
    label_positions_raw = get_label_positions_by_medical_record_id_dao(
        medical_record_id=medical_record_id,
        label_id=label_id,
        service=service,
        is_valid=is_valid,
        deleted=deleted,
        boundary=boundary,
        include_label_name=include_label_name
    )
    label_positions = [generate_label_position(**lpr) for lpr in label_positions_raw]
    return label_positions


@service_wrapper(
    logger=logger,
    msg='Get Annotations by Encounter Id',
    details=['encounter_id', 'service', 'valid_only']
)
def get_annotations_by_encounter_id(
    encounter_id: str,
    service: str = None,
    valid_only: bool = False,
) -> dict:
    """
    Get LabelPositions from DAO
    Args:
        encounter_id: str
        service: str (default None)
        valid_only: bool (default False)
    Returns:
        dict
    """
    annotations = get_annotations_by_encounter_id_dao(
        encounter_id=encounter_id,
        service=service,
        valid_only=valid_only,
    )
    return annotations


@service_wrapper(
    logger=logger,
    msg='Get Annotations by Medical Record Id',
    details=['medical_record_id', 'service', 'valid_only']
)
def get_annotations_by_medical_record_id(
    medical_record_id: str,
    service: str = None,
    boundaries_only: bool = False,
    valid_only: bool = False,
) -> dict:
    """
    Get LabelPositions from DAO
    Args:
        medical_record_id: str
        service: str (default None)
        boundaries_only: bool (default False)
        valid_only: bool (default False)
    Returns:
        dict
    """
    annotations = get_annotations_by_medical_record_id_dao(
        medical_record_id=medical_record_id,
        service=service,
        boundaries_only=boundaries_only,
        valid_only=valid_only,
    )
    return annotations


@service_wrapper(logger=logger, msg='Get Label Position Boundary', details=['encounter_id'])
def get_labels_positions_boundary(
    encounter_id: str,
    map_to_labels: bool = False
) -> LabelPositionBoundary or None:
    """
    Get LabelPositionBoundary from DB
    Args:
        encounter_id: str
        map_to_labels: bool
        raise_exception: bool whether to raise exception if no doc found
    Returns:
        List[LabelPosition] or None
    """
    label_positions = get_label_positions(encounter_id=encounter_id, boundary=True)
    start_page = next(filter(lambda lp: lp.boundary == lp_const.BOUNDARY_START ,label_positions))
    end_page = next(filter(lambda lp: lp.boundary == lp_const.BOUNDARY_END, label_positions))
    start_page = generate_label_position(**asdict(start_page))
    end_page = generate_label_position(**asdict(end_page))
    if map_to_labels:
        start_page = map_label_position_to_label(start_page)
        end_page = map_label_position_to_label(end_page)
    return LabelPositionBoundary(
        start_page=start_page,
        end_page=end_page
    )


@service_wrapper(logger=logger, msg='Get Boundaries Page Ids', details=['encounter_id'])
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


@service_wrapper(
    logger=logger,
    msg='Add Label Position',
    details=['label_position.encounter_id', 'label_position.label_id']
)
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
    label_position_dict = asdict(label_position)
    label_position_id = add_label_position_dao(**label_position_dict)
    return label_position_id


@service_wrapper(
    logger=logger,
    msg='Update Label Position',
    details=['label_position.encounter_id', 'label_position.label_id']
)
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
    label_position_dict = asdict(label_position)
    label_position_id = update_label_position_dao(label_position_dict)
    return label_position_id


@service_wrapper(logger=logger, msg='Add Label Positions')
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


@service_wrapper(
    logger=logger,
    msg='Save Create Encounter Label Positions',
    details=['medical_record_id', 'encounter_id']
)
def save_create_encounter_label_locations(
        medical_record_id: str,
        encounter_id: str,
        encounter_start: Label,
        encounter_end: Label,
        vr_labels: List[Label]
) -> List[str] or None:
    """
    Save Labels from create encounter request.

    Args:
        medical_record_id: MedicalRecord id
        encounter_id: Encounter id
        encounter_start: Encounter start label
        encounter_end: Encounter end label
        vr_labels: list of all VR labels found on the encounter.

    Returns:
        inserted IDs
    """
    service = lp_const.VR_SERVICE
    label_positions = []

    # encounter start label position
    encounter_start_lp = map_label_to_label_position(
        label=encounter_start,
        encounter_id=encounter_id,
        medical_record_id=medical_record_id,
        service=service,
        boundary=lp_const.BOUNDARY_START
    )

    # encounter end label position
    encounter_end_lp = map_label_to_label_position(
        label=encounter_end,
        encounter_id=encounter_id,
        medical_record_id=medical_record_id,
        service=service,
        boundary=lp_const.BOUNDARY_END
    )

    # add encounter start and end to label positions
    label_positions.append(encounter_start_lp)
    label_positions.append(encounter_end_lp)

    # extending the rest of the label positions
    vr_label_positions = [
        map_label_to_label_position(
            label=vr_label,
            encounter_id=encounter_id,
            medical_record_id=medical_record_id,
            service=service,
        ) for vr_label in vr_labels]
    label_positions.extend(vr_label_positions)

    return add_label_positions(label_positions)


@service_wrapper(logger=logger, msg='Save Label Positions', details=['medical_record_id', 'encounter_id', 'service'])
def save_labels(
        medical_record_id: str,
        encounter_id: str,
        service: str,
        labels: List[Label]
) -> List[str] or None:
    """
    Save Labels to Label Positions collection.

    Args:
        medical_record_id: MedicalRecord id
        encounter_id: Encounter id
        service: should be 'vr' or '
        labels: list of labels found on the encounter to upsert.

    Returns:
        upserted IDs
    """
    assert service in lp_const.SERVICES

    service = service
    label_positions = [
        map_label_to_label_position(
            label=label,
            encounter_id=encounter_id,
            medical_record_id=medical_record_id,
            service=service,
        ) for label in labels]

    return add_label_positions(label_positions)


@service_wrapper(logger=logger, msg='View Next Label Location', details=['encounter_id', 'label_id'])
def view_next_label_location(
        encounter_id: str,
        label_id: str
) -> bool:
    """
    Will delete 'top' label location

    Args:
        encounter_id: encounter_id
        label_id: label_id

    Returns:
        bool (whether can view more; whether label position is still valid)
    """
    label_position = get_label_position(
        encounter_id=encounter_id,
        label_id=label_id,
        raise_exception=True
    )
    # loop through locations deleting 'top' location
    all_deleted = True
    for i, lpl in enumerate(label_position.locations):
        # if deleted, go to next
        if lpl.deleted == True:
            continue
        # if valid (non-deleted), set to deleted and break out of loop
        else:
            lpl.deleted = True
            # if this was the last valid label position, set label to invalid
            if (i+1) == len(label_position.locations):
                label_position.is_valid = lp_const.INVALID
                label_position.deleted = True
            else:
                all_deleted = False
            break
    # update label_position
    update_label_position(label_position)
    # return whether this label is still valid (ie there ar still non-deleted locations)
    return not all_deleted


@service_wrapper(logger=logger, msg='Delete All Label Locations', details=['encounter_id', 'label_id', 'user_id'])
def delete_all_label_locations(
        encounter_id: str,
        label_id: str,
        user_id: str,
        reason: str,
        comment: str
):
    """
    Delete all locations for label and making label itself invalid

    Args:
        encounter_id: encounter_id
        label_id: label_id
        user_id: user_id of user deleting label
        reason: reason for deleting all from user
        comment: comment for deleting all from user
    """
    label_position = get_label_position(
        encounter_id=encounter_id,
        label_id=label_id,
        raise_exception=True
    )
    # loop through locations deleting all locations
    for lpl in label_position.locations:
        lpl.deleted = True
    # invalidate label itself
    label_position.is_valid = lp_const.INVALID
    label_position.deleted = True
    # update label_position
    update_label_position(label_position)
    # create deleted label attestation
    if label_position.service == lp_const.VR_SERVICE:
        attestation_type = "VR_LABEL_DELETED"
    else:
        attestation_type = "ICD_LABEL_DELETED"
    delete_icd_label_attestation(
        entity_id=encounter_id,
        user_id=user_id,
        label=map_label_position_to_label(label_position),
        reason=reason,
        comment=comment,
        attestation_type=attestation_type
    )
