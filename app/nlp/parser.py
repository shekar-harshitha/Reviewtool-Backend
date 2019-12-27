"""
This is a Parser to find ICD codes and Encounter in given text.
"""
import re
import xml.etree.ElementTree as ET

import nlp.constants as app_constants


def remove_text_tag(str_with_text: str) -> str:
    """
    Removes text tags from the XML string since it may cause problems.

    :param str_with_text: XML in a string format.
    :type str_with_text: str
    :return: Modified XML string.
    :rtype: str
    """

    xml_str_no_text_tags = re.sub(
        app_constants.TEXT_TAG_REGEX,
        app_constants.EMPTY_STRING,
        str_with_text
    )

    return xml_str_no_text_tags


def parse_codes(tree) -> dict:
    """
    Extracts information about codes and dos.

    :param tree: Parsed XML tree.
    :return: dict containing codes and dos.
    :rtype: dict
    """
    dos_boundaries_dict = {}

    # Finding DOS Boundaries.
    for dos_boundary in tree.iter(app_constants.DOS_BOUNDARY_TAG):
        dos_boundary_dict = {}
        dos_boundary_id = dos_boundary.attrib[
            app_constants.DOS_BOUNDARY_ID_ATTRIB
        ]

        # Looking for interesting children of DOS Boundary.
        for child in dos_boundary.iter():

            # DOS Boundary children that exist in codes list e.g. ICD Code.
            if child.tag == app_constants.CODE_TAG:
                if app_constants.CODE_TAG not in dos_boundary_dict:
                    dos_boundary_dict[app_constants.CODE_TAG] = []

                code_dict = child.attrib
                code_dict[app_constants.TEXT] = child.text

                dos_boundary_dict[app_constants.CODE_TAG].append(code_dict)

            # DOS Boundary that matches specified DOS tag.
            if child.tag == app_constants.DOS_TAG:
                dos_text = re.search(
                    app_constants.DATE_REGEX,
                    child.text.strip()
                ).group()

                dos_boundary_dict[app_constants.DOS_TAG] = dos_text

        dos_boundaries_dict[dos_boundary_id] = dos_boundary_dict

    return dos_boundaries_dict


def parse_name_dob(tree) -> dict:
    """
    Extracts customer name and dob.

    :param tree: Parsed XML tree
    :return: dict containing patient information.
    :rtype: dict
    """
    patient_info_dict = {}

    # Finding out patient name (assuming first instance of patient name is
    # the correct one)
    for dos_boundary in tree.iter(app_constants.DOS_BOUNDARY_TAG):
        patient_info_dict[app_constants.DOS_BOUNDARY_TAG] = dos_boundary \
            .attrib[app_constants.DOS_BOUNDARY_ID_ATTRIB]

        for patient_name_tags in dos_boundary.iter(app_constants
                                                   .PATIENT_NAME_TAG):
            patient_name = patient_name_tags.text
            patient_info_dict[app_constants.PATIENT_NAME_TAG] = patient_name
            break

        # Finding out patient dob (assuming first instance of patient name is
        # the correct one)
        for dob_tags in dos_boundary.iter(app_constants.DOS_TAG):
            dob_text = re.search(
                app_constants.DATE_REGEX,
                dob_tags.text.strip()
            ).group()
            patient_info_dict[app_constants.DOB_TAG] = dob_text
            break
        break

    return patient_info_dict

def parse_provider(tree) -> dict:
    """
    Extracts provider infomration
    
    :param tree: Parsed XML tree
    :return: dict containing provider information
    :rtype: dict
    """
    providers_dict = {}

    for dos_boundary in tree.iter(app_constants.DOS_BOUNDARY_TAG):
        dos_boundary_id = dos_boundary.attrib[
            app_constants.DOS_BOUNDARY_ID_ATTRIB
        ]

        provider_dict = {}
        for provider_tag in dos_boundary.iter(app_constants.PROVIDER_TAG):
            provider_name = provider_tag.text
            provider_dict[app_constants.PROVIDER_TAG] = provider_name

        providers_dict[dos_boundary_id] = provider_dict
        
    return providers_dict
    


def parse_xml_codes(xml_str: str) -> tuple:
    """
    Function responsible for getting the XML string and returning the required
    information.

    :param xml_str: A page text with XML tags.
    :type xml_str: str
    :return: A tuple containing XML string
    :rtype: tuple
    """

    # Replacing text tags.
    xml_str_no_text_tags = remove_text_tag(xml_str)

    # Adding 'document' enclosing tags.
    xml_str_complete = app_constants.DOCUMENT_TAG + \
        xml_str_no_text_tags + \
        app_constants.DOCUMENT_CLOSE_TAG

    # Parsing XML.
    tree = ET.fromstring(xml_str_complete)

    dos_boundary_dict = parse_codes(tree)
    patient_info_dict = parse_name_dob(tree)
    providers_dict = parse_provider(tree)

    return dos_boundary_dict, patient_info_dict, providers_dict
