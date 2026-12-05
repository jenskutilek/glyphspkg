from pathlib import Path
from unittest import TestCase

from glyphspkg.plist import parse_plist_from_path


class SmokeTest(TestCase):
    def test_init(self) -> None:
        assert (
            parse_plist_from_path(Path(__file__).parent / "data" / "G4.glyphs")
            is not None
        )
