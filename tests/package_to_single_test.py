import unittest
from pathlib import Path

from glyphspkg.package_to_single import package_to_single
from glyphspkg.paths import rmdir

JETBRAINS_PKG = "JetBrainsMono-Italic.glyphspackage"


def get_package_path(file_name):
    return Path(__file__).parent / "data" / file_name


def get_tmp_path():
    return Path(__file__).parent / "data" / "tmp"


class PackageToSingleTest(unittest.TestCase):
    def test_same_dir(self):
        package_to_single(get_package_path(JETBRAINS_PKG))
        out_file = get_package_path(JETBRAINS_PKG).with_suffix(".glyphs")
        assert out_file.is_file()
        # TODO: Check against original file?
        out_file.unlink()

    def test_with_output_dir(self):
        out_dir = get_tmp_path()
        out_dir.mkdir(exist_ok=True)
        package_to_single(get_package_path(JETBRAINS_PKG), out_dir)
        out_file = out_dir / "JetBrainsMono-Italic.glyphs"
        assert out_file.is_file()

    def test_with_output_file(self):
        out_dir = get_tmp_path()
        out_dir.mkdir(exist_ok=True)
        out_file = out_dir / "custom.glyphs"
        package_to_single(get_package_path(JETBRAINS_PKG), out_file)
        assert out_file.is_file()

    @classmethod
    def tearDownClass(cls):
        rmdir(get_tmp_path())
