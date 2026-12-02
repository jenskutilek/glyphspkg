from typing import TYPE_CHECKING, Any

import openstep_plist

if TYPE_CHECKING:
    from pathlib import Path


def parse_plist_from_path(
    plist_path: "Path",
) -> dict[Any, Any] | list[Any]:
    with open(plist_path, "r", encoding="utf-8") as f:
        d = f.read()
    return parse(d)


def save_to_plist_path(obj: dict[Any, Any] | list[Any], plist_path: "Path") -> None:
    with open(plist_path, "w", encoding="utf-8") as f:
        openstep_plist.dump(
            obj,
            f,
            unicode_escape=False,
            indent=0,
            single_line_tuples=True,
            escape_newlines=False,
            # single_line_empty_objects=True,
            # binary_spaces=False,
            # sort_keys=True,
        )


# From glyphsLib.parser
# https://github.com/googlefonts/glyphsLib
# Licensed under Apache-2.0


def parse(d: str) -> dict[Any, Any] | list[Any]:
    try:
        d = _fl7_format_clean(d)
        result: dict[Any, Any] | list[Any] = openstep_plist.loads(d, use_numbers=True)
    except openstep_plist.parser.ParseError as e:
        raise ValueError("Failed to parse file") from e
    return result


def _fl7_format_clean(d: str) -> str:
    """
    FontLab 7 glyphs source format exports include a final closing semicolon.
    This method removes the semicolon before passing the string to the parser.
    """
    # see https://github.com/googlefonts/fontmake/issues/806
    return d.rstrip(";\n")
