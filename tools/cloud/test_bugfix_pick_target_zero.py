#!/usr/bin/env python3
# pick_units.py の目安が 0 の時に、0 での割り算で落ちる不具合（U1010）の再現試験。
# {"責務":{"PickTargetZeroTest":"目安が 1 未満の時は、割り算の前に理由付きで止まることを確かめる"},
#  "処理":["目安 0 で main を呼び、SystemExit になることを確かめる（ZeroDivisionError にならないこと）","目安 1 以上は従来どおり終了することを確かめる"],
#  "副作用":{"ファイル":"一時ファイルを作る（終了時に消さない。試験の候補は小さい）"}}
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pick_units  # noqa: E402


class PickTargetZeroTest(unittest.TestCase):
    # {"責務":{"setUp":"候補の TSV を一時ファイルに作る"},"副作用":{"ファイル":"一時ファイルを作る"}}
    def setUp(self):
        f = tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8")
        f.write("U1\t1\t3000\ta\tdoc\nU2\t2\t3000\tb\tdoc\n")
        f.close()
        self.path = f.name

    # {"責務":{"test_zero_target_stops_with_message":"目安 0 は ZeroDivisionError ではなく、理由付きの SystemExit になることを確かめる"},"副作用":"なし"}
    def test_zero_target_stops_with_message(self):
        with mock.patch.object(sys, "argv", ["pick_units.py", self.path, "0"]):
            with self.assertRaises(SystemExit) as cm:
                pick_units.main()
        self.assertIsInstance(cm.exception.code, str)
        self.assertIn("1 以上", cm.exception.code)

    # {"責務":{"test_positive_target_still_runs":"目安 1 以上では従来どおり候補が表示され、終了することを確かめる"},"副作用":"標準出力を読むだけ"}
    def test_positive_target_still_runs(self):
        with mock.patch.object(sys, "argv", ["pick_units.py", self.path, "5000"]):
            with mock.patch("builtins.print") as printed:
                pick_units.main()
        text = "\n".join(str(c.args[0]) for c in printed.call_args_list)
        self.assertIn("U1", text)
        self.assertIn("合計見積もり: 6000 行", text)


if __name__ == "__main__":
    unittest.main()
