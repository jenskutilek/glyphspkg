import unittest
from pathlib import Path

from glyphspkg.paths import rmdir
from glyphspkg.single_to_package import single_to_package

JETBRAINS_MONO = "JetBrainsMono-Italic_orig.glyphs"


def get_mono_path(file_name):
    return Path(__file__).parent / "data" / file_name


def get_tmp_path():
    return Path(__file__).parent / "data" / "tmp"


class SingleToPackageTest(unittest.TestCase):
    def test_same_dir(self):
        single_to_package(get_mono_path(JETBRAINS_MONO))
        out_file = get_mono_path(JETBRAINS_MONO).with_suffix(".glyphspackage")
        assert out_file.is_dir()
        # TODO: Check against original file?
        rmdir(out_file)

    def test_with_output_dir(self):
        out_dir = get_tmp_path()
        out_dir.mkdir(exist_ok=True)
        single_to_package(get_mono_path(JETBRAINS_MONO), out_dir)
        out_file = out_dir / "JetBrainsMono-Italic_orig.glyphspackage"
        assert out_file.is_dir()

    def test_with_output_file(self):
        out_dir = get_tmp_path()
        out_dir.mkdir(exist_ok=True)
        out_file = out_dir / "custom.glyphspackage"
        single_to_package(get_mono_path(JETBRAINS_MONO), out_file)
        assert out_file.is_dir()

    @classmethod
    def tearDownClass(cls):
        rmdir(get_tmp_path())
