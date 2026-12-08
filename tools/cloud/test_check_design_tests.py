#!/usr/bin/env python3
# 設計書の試験名の検査（check_design_tests.py）の試験（U76）。
# {"責務":{"CheckDesignTestsTest":"名前が試験にあれば通し、無ければ一覧に出すことを一時ファイルで確かめる"},
#  "処理":["設計書の表と試験のファイルを一時フォルダに作り、検査の結果を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_design_tests as c  # noqa: E402

DOC = """# 設計
### 仕様と試験の対応

| 仕様 | 試験 |
| --- | --- |
| 基本 | `TestAlpha`・`test_beta` |
| 誤り | `TestGone` |

## 次の節
`TestNotInTable`
"""


class CheckDesignTestsTest(unittest.TestCase):
    # {"責務":{"CheckDesignTestsTest":"試験名の検査が、実在する名前を通し、無い名前だけを挙げることを確かめる"}}

    def setUp(self):
        # {"責務":{"setUp":"設計書と試験のフォルダを一時的に作る"},"処理":["表のある設計書と、一つだけ名前のある試験を置く"]}
        self.root = Path(tempfile.mkdtemp(prefix="design-tests-"))
        self.doc = self.root / "doc.md"
        self.doc.write_text(DOC, encoding="utf-8")
        self.tests = self.root / "tests"
        self.tests.mkdir()
        (self.tests / "a_test.go").write_text("func TestAlpha(t *testing.T) {}\n", encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["作ったファイルとフォルダを消す"]}
        for p in sorted(self.root.rglob("*"), reverse=True):
            p.unlink() if p.is_file() else p.rmdir()
        self.root.rmdir()

    def test_missing_names_are_listed_only_from_table(self):
        # {"責務":{"test_missing_names_are_listed_only_from_table":"表にある無い名前だけを挙げ、表の外の名前は見ないことを確かめる"}}
        self.assertEqual(c.check(self.doc, [self.tests]), ["TestGone", "test_beta"])

    def test_present_name_passes(self):
        # {"責務":{"test_present_name_passes":"試験の本文に名前があれば、無い一覧に入らないことを確かめる"}}
        (self.tests / "test_b.py").write_text("def test_beta():\n    pass\n", encoding="utf-8")
        self.assertEqual(c.check(self.doc, [self.tests]), ["TestGone"])


if __name__ == "__main__":
    unittest.main()
