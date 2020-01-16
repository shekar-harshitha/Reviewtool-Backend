"""
This is a Parser to find ICD codes and Encounter in given text.
"""
import re
import xml.etree.ElementTree as etree

import nlp.constants as app_constants
from logger import XmlParserLogger as logger


def remove_text_tag(str_with_text: str) -> str:
    """
    Removes text tags from the XML string since it may cause problems.

    :param str_with_text: XML in a string format.
    :type str_with_text: str
    :return: Modified XML string.
    :rtype: str
    """

    ocr_tags = [
        app_constants.TEXT_TAG_REGEX,
        app_constants.BOLD_REGEX,
        app_constants.HLINE_REGEX,
        app_constants.TAB_REGEX
    ]

    xml_str_no_text_tags = str_with_text

    for ocr_tag in ocr_tags:
        xml_str_no_text_tags = re.sub(
            ocr_tag,
            app_constants.EMPTY_STRING,
            xml_str_no_text_tags
        )

    xml_str_no_text_ignore_tags = re.sub(
        app_constants.IGNORE_TAG_REGEX,
        app_constants.EMPTY_STRING,
        xml_str_no_text_tags,
        flags=re.DOTALL
    )

    return xml_str_no_text_ignore_tags


def parse_codes(dos_boundary) -> dict:
    """
    Extracts information about codes and dos.

    :param tree: Parsed XML tree.
    :return: dict containing codes and dos.
    :rtype: dict
    """
    # Finding DOS Boundaries.
    dos_boundary_dict = {}
    dos_not_found = True

    # Looking for interesting children of DOS Boundary.
    for child in dos_boundary.iter():

        # DOS Boundary children that exist in codes list e.g. ICD Code.
        if child.tag == app_constants.XmlTags.CODE_TAG.value:
            # Modify following to change the logic regarding code tag.
            if app_constants.XmlTags.CODE_TAG.value not in dos_boundary_dict:
                dos_boundary_dict[app_constants.XmlTags.CODE_TAG.value] = [
                ]

            code_dict = child.attrib

            if child.text is not None:
                code_dict[app_constants.TEXT] = child.text.strip()
            else:
                code_dict[app_constants.TEXT] = ''

            dos_boundary_dict[app_constants.XmlTags.CODE_TAG.value].append(
                code_dict)

        # DOS Boundary that matches specified DOS tag.
        if dos_not_found:
            if child.tag == app_constants.XmlTags.DOS_TAG.value:
                # Modify following to change the logic regarding dos tag.
                if child.text is not None \
                   and child.text.strip() != '':
                    dos_text = re.search(
                        app_constants.DATE_REGEX,
                        child.text
                    ).group()

                    dos_boundary_dict[app_constants.XmlTags.DOS_TAG
                                      .value] = dos_text

                    dos_not_found = False
                else:
                    continue

    return dos_boundary_dict


def parse_name_dob(dos_boundary) -> dict:
    """
    Extracts customer name and dob.

    :param tree: Parsed XML tree
    :return: dict containing patient information.
    :rtype: dict
    """
    patient_info_dict = {}

    for patient_name_tags in dos_boundary.iter(app_constants
                                               .XmlTags
                                               .PATIENT_NAME_TAG
                                               .value):
        # Modify following to change the logic regarding patname tag.
        if patient_name_tags.text is not None \
           and patient_name_tags.text.strip() != '':
            patient_name = patient_name_tags.text
            patient_info_dict[app_constants.XmlTags
                              .PATIENT_NAME_TAG
                              .value] = patient_name
        else:
            continue

        # This `break` makes sure that the first instance of the tag is
        # inserted.
        break

    # Finding out patient dob (assuming first instance of patient name is
    # the correct one)
    for dob_tags in dos_boundary.iter(app_constants.XmlTags.DOB_TAG.value):
        # Modify following to change the logic regarding dob tag.
        if dob_tags.text is not None\
           and dob_tags.text.strip() != '':
            dob_text = re.search(
                app_constants.DATE_REGEX,
                dob_tags.text
            ).group()
            patient_info_dict[app_constants.XmlTags.DOB_TAG.value] = dob_text
        else:
            continue

        # This `break` makes sure that the first instance of the tag is
        # inserted.
        break

    return patient_info_dict


def parse_provider(dos_boundary) -> dict:
    """
    Extracts provider infomration

    :param tree: Parsed XML tree
    :return: dict containing provider information
    :rtype: dict
    """
    provider_dict = {}
    for provider_tag in dos_boundary.iter(app_constants
                                          .XmlTags
                                          .PROVIDER_TAG
                                          .value):
        # Modify following to change the logic regarding provider tag.
        if provider_tag.text is not None \
           and provider_tag.text.strip() != '':
            provider_name = provider_tag.text
            provider_dict[app_constants.XmlTags.PROVIDER_TAG
                          .value] = provider_name
        else:
            continue

        # This `break` makes sure that the first instance of the tag is
        # inserted.
        break

    return provider_dict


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
    xml_str_complete = app_constants.XmlTags.DOCUMENT_TAG.value + \
        xml_str_no_text_tags + \
        app_constants.XmlTags.DOCUMENT_CLOSE_TAG.value

    try:
        # Parsing XML.
        tree = etree.fromstring(xml_str_complete)
        logger.info(app_constants.XML_PARSE_SUCCESS)
    except etree.ParseError as e:
        raise e

    dos_boundary_dict = {}
    patient_info_dict = {}
    providers_dict = {}

    for dos_boundary in tree.iter(app_constants.XmlTags.DOS_BOUNDARY_TAG.value):
        dos_boundary_id = dos_boundary.attrib[
            app_constants.XmlTags.DOS_BOUNDARY_ID_ATTRIB.value
        ]
        logger.info(app_constants.DOS_BOUNDARY_FOUND + str(dos_boundary_id))

        dos_boundary_dict[dos_boundary_id] = parse_codes(dos_boundary)
        logger.info(app_constants.CODES_PARSE_SUCCESS)

        patient_info_dict[dos_boundary_id] = parse_name_dob(dos_boundary)
        logger.info(app_constants.PATIENT_INFO_PARSE_SUCCESS)

        providers_dict[dos_boundary_id] = parse_provider(dos_boundary)
        logger.info(app_constants.PROVIDER_INFO_PARSE_SUCCESS)

    return dos_boundary_dict, patient_info_dict, providers_dict
