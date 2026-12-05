import logging
from typing import TYPE_CHECKING, Any

from glyphspkg.filenames import unique_feature_file_name, userNameToFileName
from glyphspkg.paths import build_output_file_path, rmdir
from glyphspkg.plist import parse_plist_from_path, save_to_plist_path

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)


def single_to_package(input_path: "Path", output_path: "Path | None" = None) -> "Path":
    output_file_path = build_output_file_path(input_path, output_path, ".glyphspackage")
    if input_path == output_file_path:
        logger.error(f"Saving would overwrite the input file {input_path}")
        raise FileExistsError

    # The main dict
    glyphs_file = parse_plist_from_path(input_path)
    if isinstance(glyphs_file, list):
        logger.error(
            f"Parse error. The file should parse as a dict, not list: {input_path}"
        )
        raise TypeError

    logger.info(f"Saving: {output_file_path}")

    # Remove the directory if it exists
    if output_file_path.exists():
        logger.info(f"Output file exists, overwriting: <{output_file_path}>")
        if output_file_path.is_dir():
            rmdir(output_file_path)
        else:
            output_file_path.unlink()

    if glyphs_file.get(".formatVersion") == 4:
        logger.info("Processing Glyphs 4 file format extensions...")
        (output_file_path / "features").mkdir(parents=True)
        existing: set[str] = set()
        for key in ("classes", "featurePrefixes", "features"):
            for ot_class in glyphs_file.get(key, []):
                if "code" in ot_class:
                    class_file_name = unique_feature_file_name(key, ot_class, existing)
                    class_file_path = output_file_path / "features" / class_file_name
                    class_content = ot_class.get("code")
                    ot_class["file"] = class_file_name
                    if "code" in ot_class:
                        del ot_class["code"]
                    if class_content is not None:
                        with open(class_file_path, "w", encoding="utf-8") as f:
                            f.write(class_content)

        if "note" in glyphs_file:
            note = glyphs_file["note"]
            if note is not None:
                with open(output_file_path / "note.md", "w", encoding="utf-8") as f:
                    f.write(note)
            del glyphs_file["note"]

        convert_kerning(glyphs_file, output_file_path)

    # Make the directory structure
    (output_file_path / "glyphs").mkdir(parents=True)

    # Glyphs
    glyphs = glyphs_file.get("glyphs", [])
    convert_glyphs(glyphs, output_file_path)

    display_strings = glyphs_file.get("DisplayStrings", [])
    if display_strings:
        convert_uistate({"displayStrings": display_strings}, output_file_path)

    # Fontinfo
    # The font info is the original glyphs file structure with the separately written
    # keys removed
    for key in ("DisplayStrings", "glyphs"):
        if key in glyphs_file:
            del glyphs_file[key]
    convert_fontinfo(glyphs_file, output_file_path)

    return output_file_path


def convert_fontinfo(
    fontinfo: dict[Any, Any] | list[Any],
    output_path: "Path",
) -> None:
    save_to_plist_path(fontinfo, output_path / "fontinfo.plist")


def convert_glyphs(
    glyphs: dict[Any, Any] | list[Any],
    output_path: "Path",
) -> None:
    order = []
    for glyph in glyphs:
        name = glyph["glyphname"]
        order.append(name)
        save_to_plist_path(
            glyph, output_path / "glyphs" / f"{userNameToFileName(name)}.glyph"
        )
    convert_order(order, output_path)


def convert_kerning(
    glyphs_file: dict[str, Any],
    output_path: "Path",
) -> None:
    kerning = {}
    for key in ("kerningLTR", "kerningRTL", "kerningVertical"):
        data = glyphs_file.pop(key, None)
        if data:
            kerning[key] = data
    if kerning:
        save_to_plist_path(kerning, output_path / "kerning.plist")


def convert_order(
    order: dict[Any, Any] | list[Any],
    output_path: "Path",
) -> None:
    save_to_plist_path(order, output_path / "order.plist")


def convert_uistate(
    uistate: dict[str, list[str]],
    output_path: "Path",
) -> None:
    save_to_plist_path(uistate, output_path / "UIState.plist")
