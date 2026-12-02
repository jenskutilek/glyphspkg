import logging
from typing import TYPE_CHECKING, Any

from glyphspkg.filenames import userNameToFileName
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
                print(ot_class)
                if "code" in ot_class:
                    if key == "classes":
                        kind = "@"
                        class_name = ot_class.get("name")
                    elif key == "featurePrefixes":
                        kind = "_"
                        class_name = ot_class.get("name")
                    else:
                        kind = ""
                        class_name = ot_class.get("tag")
                    if class_name is None:
                        logger.error(f"Got empty class name: {ot_class}")
                        continue

                    unique_name = userNameToFileName(class_name, existing)

                    class_file_name = f"{kind}{unique_name}.fea"
                    existing.add(class_file_name)
                    class_file_path = output_file_path / "features" / class_file_name
                    class_content = ot_class["code"]
                    ot_class["file"] = class_file_name
                    del ot_class["code"]
                    if class_content.strip():
                        with open(class_file_path, "w", encoding="utf-8") as f:
                            f.write(class_content)

    # Make the directory structure
    (output_file_path / "glyphs").mkdir(parents=True)

    # Glyphs
    glyphs = glyphs_file.get("glyphs", [])
    convert_glyphs(glyphs, output_file_path)

    uistate = {"displayStrings": glyphs_file.get("DisplayStrings", [])}
    convert_uistate(uistate, output_file_path)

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


def convert_order(
    order: dict[Any, Any] | list[Any],
    output_path: "Path",
) -> None:
    save_to_plist_path(order, output_path / "order.plist")


def convert_uistate(
    uistate: dict[Any, Any] | list[Any],
    output_path: "Path",
) -> None:
    save_to_plist_path(uistate, output_path / "UIState.plist")
