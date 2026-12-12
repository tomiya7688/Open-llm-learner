# 退避先が成果物のフォルダ（out_dir）と docs/design の内側なら拒否することを確かめる（一時フォルダだけを使う）。
# {"責務":{"module":"spill.open_spill の保護フォルダの検査（_refuse_protected・_inside）"}}
import os
import tempfile
import unittest
from unittest import mock

import spill


class SpillFolderCheckTest(unittest.TestCase):
    # {"責務":{"test_inside_artifact_folder_refused":"成果物のフォルダの内側の退避先は、フォルダを作る前に拒否する"}}
    def test_inside_artifact_folder_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "out")
            os.mkdir(out)
            os.mkdir(os.path.join(out, "sub"))
            with self.assertRaises(spill.SpillError):
                spill.open_spill({"spill_dir": os.path.join(out, "sub"), "spill_limit_bytes": 10, "out_dir": out})
            self.assertEqual(os.listdir(os.path.join(out, "sub")), [])

    # {"責務":{"test_inside_design_dir_refused":"docs/design の内側の退避先は拒否する（保護フォルダを一時フォルダに差し替えて確かめる）"}}
    def test_inside_design_dir_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            design = os.path.join(tmp, "design")
            os.mkdir(design)
            with mock.patch.object(spill, "DESIGN_DIR", design):
                with self.assertRaises(spill.SpillError):
                    spill.open_spill({"spill_dir": os.path.join(design, "x"), "spill_limit_bytes": 10})
                with self.assertRaises(spill.SpillError):
                    spill.open_spill({"spill_dir": design, "spill_limit_bytes": 10})

    # {"責務":{"test_exact_folder_refused":"成果物のフォルダそのものを退避先にする時も拒否する（末尾の区切りや .. を含んでも同じ）"}}
    def test_exact_folder_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "out")
            os.mkdir(out)
            for base in (out, out + os.sep, os.path.join(out, "..", "out")):
                with self.assertRaises(spill.SpillError, msg=base):
                    spill.open_spill({"spill_dir": base, "spill_limit_bytes": 10, "out_dir": out})

    # {"責務":{"test_outside_allowed_and_prefix_not_confused":"外の退避先は許し、名前の前方一致だけ（out と out2）では内側と誤判定しない"}}
    def test_outside_allowed_and_prefix_not_confused(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "out")
            sibling = os.path.join(tmp, "out2")
            os.mkdir(out)
            os.mkdir(sibling)
            area, warnings = spill.open_spill({"spill_dir": sibling, "spill_limit_bytes": 10, "out_dir": out})
            self.assertIsNotNone(area)
            self.assertEqual(warnings, [])
            area.cleanup()
            self.assertTrue(spill._inside(os.path.join(out, "a"), out))
            self.assertFalse(spill._inside(sibling, out))


if __name__ == "__main__":
    unittest.main()
