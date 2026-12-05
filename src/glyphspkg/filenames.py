# From fontTools.misc.filenames
# https://github.com/fonttools/fonttools
# Licensed under the MIT licence

"""
This module implements the algorithm for converting between a "user name" -
something that a user can choose arbitrarily inside a font editor - and a file
name suitable for use in a wide range of operating systems and filesystems.

The `UFO 3 specification <http://unifiedfontobject.org/versions/ufo3/conventions/>`_
provides an example of an algorithm for such conversion, which avoids illegal
characters, reserved file names, ambiguity between upper- and lower-case
characters, and clashes with existing files.

This code was originally copied from
`ufoLib <https://github.com/unified-font-object/ufoLib/blob/8747da7/Lib/ufoLib/filenames.py>`_
by Tal Leming and is copyright (c) 2005-2016, The RoboFab Developers:

-	Erik van Blokland
-	Tal Leming
-	Just van Rossum
"""

import logging
from typing import TYPE_CHECKING

illegalCharacters = r"\" * + / : < > ? [ \ ] | \0".split(" ")  # noqa: SIM905
illegalCharacters += [chr(i) for i in range(1, 32)]
illegalCharacters += [chr(0x7F)]
reservedFileNames = "CON PRN AUX CLOCK$ NUL A:-Z: COM1".lower().split(" ")
reservedFileNames += "LPT1 LPT2 LPT3 COM2 COM3 COM4".lower().split(" ")
maxFileNameLength = 255

if TYPE_CHECKING:
    from collections.abc import Collection

logger = logging.getLogger(__name__)


class NameTranslationError(Exception):
    pass


def userNameToFileName(
    userName: str,
    existing: "Collection[str] | None" = None,
    prefix: str = "",
    suffix: str = "",
) -> str:
    """
    Converts from a user name to a file name.

    Args:
        userName (str): The input file name.
        existing (Collection[str] | None, optional): A case-insensitive list of all existing file names. Defaults to None.
        prefix (str, optional): Prefix to be prepended to the file name. Defaults to "".
        suffix (str, optional): Suffix to be appended to the file name. Defaults to "".

    Raises:
        TypeError: If the provided userName is not a str.
        NameTranslationError: If no suitable name could be generated.

    Returns:
        str: A suitable filename.
    """
    # the incoming name must be a str
    if existing is None:
        existing = set()
    if not isinstance(userName, str):
        raise TypeError("The value for userName must be a string.")
    # establish the prefix and suffix lengths
    prefixLength = len(prefix)
    suffixLength = len(suffix)
    # replace an initial period with an _
    # if no prefix is to be added
    if not prefix and userName[0] == ".":
        userName = "_" + userName[1:]
    # filter the user name
    filteredUserName = []
    for character in userName:
        # replace illegal characters with _
        if character in illegalCharacters:
            character = "_"
        # add _ to all non-lower characters
        elif character != character.lower():
            character += "_"
        filteredUserName.append(character)
    userName = "".join(filteredUserName)
    # clip to 255
    sliceLength = maxFileNameLength - prefixLength - suffixLength
    userName = userName[:sliceLength]
    # test for illegal files names
    parts = []
    for part in userName.split("."):
        if part.lower() in reservedFileNames:
            part = "_" + part
        parts.append(part)
    userName = ".".join(parts)
    # test for clash
    fullName = prefix + userName + suffix
    if fullName.lower() in existing:
        fullName = handleClash1(userName, existing, prefix, suffix)
    # finished
    return fullName


def handleClash1(
    userName: str,
    existing: "Collection[str] | None" = None,
    prefix: str = "",
    suffix: str = "",
) -> str:
    """
    Handle file name clashes, variant 1.

    Args:
        userName (str): _description_
        existing (Collection[str] | None, optional): A case-insensitive list of all existing file names. Defaults to None.
        prefix (str, optional): Prefix to be prepended to the file name. Defaults to "".
        suffix (str, optional): Suffix to be appended to the file name. Defaults to "".

    Returns:
        str: The final name.
    """
    # if the prefix length + user name length + suffix length + 15 is at
    # or past the maximum length, silce 15 characters off of the user name
    if existing is None:
        existing = set()
    prefixLength = len(prefix)
    suffixLength = len(suffix)
    if prefixLength + len(userName) + suffixLength + 15 > maxFileNameLength:
        l = prefixLength + len(userName) + suffixLength + 15
        sliceLength = maxFileNameLength - l
        userName = userName[:sliceLength]
    finalName: str | None = None
    # try to add numbers to create a unique name
    counter = 1
    while finalName is None:
        name = userName + str(counter).zfill(15)
        fullName = prefix + name + suffix
        if fullName.lower() not in existing:
            finalName = fullName
            break
        else:
            counter += 1
        if counter >= 999999999999999:
            break
    # if there is a clash, go to the next fallback
    if finalName is None:
        finalName = handleClash2(existing, prefix, suffix)
    # finished
    return finalName


def handleClash2(
    existing: "Collection[str] | None" = None, prefix: str = "", suffix: str = ""
) -> str:
    """
    Handle file name clashes, variant 2.

    Args:
        existing (Collection[str] | None, optional): A case-insensitive list of all existing file names. Defaults to None.
        prefix (str, optional): Prefix to be prepended to the file name. Defaults to "".
        suffix (str, optional): Suffix to be appended to the file name. Defaults to "".

    Returns:
        str: The final name.

    Raises:
        NameTranslationError: If no suitable name could be generated.
    """
    # calculate the longest possible string
    if existing is None:
        existing = []
    maxLength = maxFileNameLength - len(prefix) - len(suffix)
    maxValue = int("9" * maxLength)
    # try to find a number
    finalName: str | None = None
    counter = 1
    while finalName is None:
        fullName = prefix + str(counter) + suffix
        if fullName.lower() not in existing:
            finalName = fullName
            break
        else:
            counter += 1
        if counter >= maxValue:
            break
    # raise an error if nothing has been found
    if finalName is None:
        raise NameTranslationError("No unique name could be found.")
    # finished
    return finalName


# Names for feature files in Glyphs 4, after https://github.com/schriftgestalt/GlyphsSDK/blob/Glyphs4/GlyphsFileFormat/GlyphsFileFormatv4.md


def unique_feature_file_name(key: str, ot_class: dict, existing: set[str]) -> str:
    logger.warning(unique_feature_file_name)
    if key == "classes":
        class_name = ot_class.get("name")
        if class_name is None:
            raise KeyError(f"Missing name key: {ot_class}")
        if not class_name:
            raise ValueError(f"Empty class name in {ot_class}")
        prefix = "@"
    elif key == "featurePrefixes":
        class_name = ot_class.get("name")
        if class_name is None:
            raise KeyError(f"Missing name key: {ot_class}")
        if not class_name:
            raise ValueError(f"Empty feature prefix name in {ot_class}")
        prefix = "_"
    elif key == "features":
        class_name = ot_class.get("tag")
        if class_name is None:
            raise KeyError(f"Missing tag key: {ot_class}")
        if not class_name:
            raise ValueError(f"Empty feature tag in {ot_class}")
        prefix = ""
    else:
        raise ValueError(
            f"Unknown OT code key: '{key}' (expected classes, featurePrefixes, or features)"
        )

    i = 1
    class_file_name = f"{prefix}{class_name}"
    while class_file_name.lower() in existing:
        i += 1
        class_file_name = f"{prefix}{class_name}.{i}"

    existing.add(class_file_name.lower())

    return f"{class_file_name}.fea"
