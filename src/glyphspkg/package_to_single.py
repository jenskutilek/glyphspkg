import logging
from typing import TYPE_CHECKING, Any

from glyphspkg.filenames import userNameToFileName
from glyphspkg.paths import build_output_file_path
from glyphspkg.plist import parse_plist_from_path, save_to_plist_path

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)


def package_to_single(input_path: "Path", output_path: "Path | None" = None) -> "Path":
    output_file_path = build_output_file_path(input_path, output_path)
    if input_path == output_file_path:
        raise FileExistsError(f"Saving would overwrite the input file {input_path}")

    # The main dict
    glyphs_file = convert_fontinfo(input_path)
    if isinstance(glyphs_file, list):
        logger.error(
            "Parse error. The fontinfo file should parse as a dict, not list: "
            f"{input_path}"
        )
        raise TypeError

    # Glyph order, is used to read individual glyphs files
    glyph_order = convert_order(input_path)

    # All glyphs files derived from the Glyph order list
    glyphs = []
    for glyph_name in glyph_order:
        file_name = userNameToFileName(glyph_name)
        file_path = input_path / "glyphs" / f"{file_name}.glyph"
        if not file_path.is_file():
            logger.warning(
                f"Glyph file not found for glyph '{glyph_name}': "
                f"{file_name}, glyph will be missing in converted file."
            )
            continue

        glyph = parse_plist_from_path(file_path)
        glyphs.append(glyph)

    glyphs_file["glyphs"] = glyphs

    # UIState, current display strings
    uistate = convert_uistate(input_path)
    if isinstance(uistate, list):
        logger.error(
            "Parse error. The uistate file should parse as a dict, not list: "
            f"{input_path}"
        )
        raise TypeError

    if uistate:
        # Why the different key casing?
        glyphs_file["DisplayStrings"] = uistate["displayStrings"]

    if glyphs_file.get(".formatVersion") == 4:
        logger.info("Processing Glyphs 4 file format extensions...")
        for key in ("classes", "featurePrefixes", "features"):
            for ot_class in glyphs_file.get(key, []):
                if "file" in ot_class:
                    class_file_name = ot_class["file"]
                    class_file_path = input_path / "features" / class_file_name
                    with open(class_file_path, "r", encoding="utf-8") as f:
                        class_content = f.read()
                    ot_class["code"] = class_content
                    del ot_class["file"]

        note = convert_note(input_path)
        if note is not None:
            glyphs_file["note"] = note

        kerning = convert_kerning(input_path)
        if not isinstance(kerning, dict):
            logger.error(
                "Parse error. The kerning file should parse as a dict, not list: "
                f"{input_path}"
            )
            raise TypeError
        for key in ("kerningLTR", "kerningRTL", "kerningVertical"):
            data = kerning.get(key)
            if data:
                glyphs_file[key] = data

    logger.info(f"Saving: {output_file_path}")
    save_to_plist_path(glyphs_file, output_file_path)
    return output_file_path


def convert_fontinfo(input_path: "Path") -> dict[Any, Any] | list[Any]:
    return parse_plist_from_path(input_path / "fontinfo.plist")


def convert_kerning(input_path: "Path") -> dict[Any, Any] | list[Any]:
    kerning_path = input_path / "kerning.plist"
    if kerning_path.is_file():
        return parse_plist_from_path(input_path / "kerning.plist")
    else:
        return {}


def convert_note(input_path: "Path") -> str | None:
    note_path = input_path / "note.md"
    note = None
    if note_path.is_file():
        with open(note_path, "r", encoding="utf-8") as f:
            note = f.read()
    return note


def convert_order(input_path: "Path") -> dict[Any, Any] | list[Any]:
    return parse_plist_from_path(input_path / "order.plist")


def convert_uistate(input_path: "Path") -> dict[Any, Any] | list[Any]:
    uistate_path = input_path / "UIState.plist"
    if not uistate_path.is_file():
        return {}

    return parse_plist_from_path(uistate_path)
