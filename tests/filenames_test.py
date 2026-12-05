import unittest

from glyphspkg.filenames import (
    handleClash1,
    handleClash2,
    unique_feature_file_name,
    userNameToFileName,
)


class FilenamesTest(unittest.TestCase):
    def test_userNameToFileName_1(self) -> None:
        assert userNameToFileName("a") == "a"

    def test_userNameToFileName_2(self) -> None:
        assert userNameToFileName("A") == "A_"

    def test_userNameToFileName_3(self) -> None:
        assert userNameToFileName("AE") == "A_E_"

    def test_userNameToFileName_4(self) -> None:
        assert userNameToFileName("Ae") == "A_e"

    def test_userNameToFileName_5(self) -> None:
        assert userNameToFileName("ae") == "ae"

    def test_userNameToFileName_6(self) -> None:
        assert userNameToFileName("aE") == "aE_"

    def test_userNameToFileName_7(self) -> None:
        assert userNameToFileName("a.alt") == "a.alt"

    def test_userNameToFileName_8(self) -> None:
        assert userNameToFileName("A.alt") == "A_.alt"

    def test_userNameToFileName_9(self) -> None:
        assert userNameToFileName("A.Alt") == "A_.A_lt"

    def test_userNameToFileName_10(self) -> None:
        assert userNameToFileName("A.aLt") == "A_.aL_t"

    def test_userNameToFileName_11(self) -> None:
        assert userNameToFileName("A.alT") == "A_.alT_"

    def test_userNameToFileName_12(self) -> None:
        assert userNameToFileName("T_H") == "T__H_"

    def test_userNameToFileName_13(self) -> None:
        assert userNameToFileName("T_h") == "T__h"

    def test_userNameToFileName_14(self) -> None:
        assert userNameToFileName("t_h") == "t_h"

    def test_userNameToFileName_15(self) -> None:
        assert userNameToFileName("F_F_I") == "F__F__I_"

    def test_userNameToFileName_16(self) -> None:
        assert userNameToFileName("f_f_i") == "f_f_i"

    def test_userNameToFileName_17(self) -> None:
        assert userNameToFileName("Aacute_V.swash") == "A_acute_V_.swash"

    def test_userNameToFileName_18(self) -> None:
        assert userNameToFileName(".notdef") == "_notdef"

    def test_userNameToFileName_19(self) -> None:
        assert userNameToFileName("con") == "_con"

    def test_userNameToFileName_20(self) -> None:
        assert userNameToFileName("CON") == "C_O_N_"

    def test_userNameToFileName_21(self) -> None:
        assert userNameToFileName("con.alt") == "_con.alt"

    def test_userNameToFileName_22(self) -> None:
        assert userNameToFileName("alt.con") == "alt._con"

    def test_handleClash1_1(self) -> None:
        prefix = ("0" * 5) + "."
        suffix = "." + ("0" * 10)
        existing = ["a" * 5]
        e = list(existing)
        assert handleClash1(
            userName="A" * 5, existing=e, prefix=prefix, suffix=suffix
        ) == ("00000.AAAAA000000000000001.0000000000")

    def test_handleClash1_2(self) -> None:
        prefix = ("0" * 5) + "."
        suffix = "." + ("0" * 10)
        existing = ["a" * 5]
        e = list(existing)
        e.append(prefix + "aaaaa" + "1".zfill(15) + suffix)
        assert handleClash1(
            userName="A" * 5, existing=e, prefix=prefix, suffix=suffix
        ) == ("00000.AAAAA000000000000002.0000000000")

    def test_handleClash1_3(self) -> None:
        prefix = ("0" * 5) + "."
        suffix = "." + ("0" * 10)
        existing = ["a" * 5]
        e = list(existing)
        e.append(prefix + "AAAAA" + "2".zfill(15) + suffix)
        assert handleClash1(
            userName="A" * 5, existing=e, prefix=prefix, suffix=suffix
        ) == ("00000.AAAAA000000000000001.0000000000")

    def test_handleClash2_1(self) -> None:
        prefix = ("0" * 5) + "."
        suffix = "." + ("0" * 10)
        existing = [prefix + str(i) + suffix for i in range(100)]
        e = list(existing)
        assert handleClash2(existing=e, prefix=prefix, suffix=suffix) == (
            "00000.100.0000000000"
        )

    def test_handleClash2_2(self) -> None:
        prefix = ("0" * 5) + "."
        suffix = "." + ("0" * 10)
        existing = [prefix + str(i) + suffix for i in range(100)]
        e = list(existing)
        e.remove(prefix + "1" + suffix)
        assert handleClash2(existing=e, prefix=prefix, suffix=suffix) == (
            "00000.1.0000000000"
        )

    def test_handleClash2_3(self) -> None:
        prefix = ("0" * 5) + "."
        suffix = "." + ("0" * 10)
        existing = [prefix + str(i) + suffix for i in range(100)]
        e = list(existing)
        e.remove(prefix + "2" + suffix)
        assert handleClash2(existing=e, prefix=prefix, suffix=suffix) == (
            "00000.2.0000000000"
        )

    def test_unique_feature_file_name__classes(self) -> None:
        key = "classes"
        ot_class = {"name": "Uppercase"}
        existing: set[str] = set()
        # Add a class name
        assert unique_feature_file_name(key, ot_class, existing) == "@Uppercase.fea"
        assert existing == {"@uppercase"}
        # Add the same name again
        assert unique_feature_file_name(key, ot_class, existing) == "@Uppercase.2.fea"
        assert existing == {"@uppercase", "@uppercase.2"}

    def test_unique_feature_file_name__features(self) -> None:
        key = "features"
        ot_class = {"tag": "aalt"}
        existing: set[str] = set()
        # Add a class name
        assert unique_feature_file_name(key, ot_class, existing) == "aalt.fea"
        assert existing == {"aalt"}
        # Add the same name again
        assert unique_feature_file_name(key, ot_class, existing) == "aalt.2.fea"
        assert existing == {"aalt", "aalt.2"}

    def test_unique_feature_file_name__prefix(self) -> None:
        key = "featurePrefixes"
        ot_class = {"name": "MyPrefix"}
        existing: set[str] = set()
        # Add a class name
        assert unique_feature_file_name(key, ot_class, existing) == "_MyPrefix.fea"
        assert existing == {"_myprefix"}
        # Add the same name again
        assert unique_feature_file_name(key, ot_class, existing) == "_MyPrefix.2.fea"
        assert existing == {"_myprefix", "_myprefix.2"}

    def test_unique_feature_file_name__raises_missing_class_name(self) -> None:
        key = "classes"
        ot_class: dict = {}
        existing: set[str] = set()
        self.assertRaises(KeyError, unique_feature_file_name, key, ot_class, existing)

    def test_unique_feature_file_name__raises_key(self) -> None:
        key = "invalid"
        ot_class = {"name": "MyPrefix"}
        existing: set[str] = set()
        self.assertRaises(ValueError, unique_feature_file_name, key, ot_class, existing)
