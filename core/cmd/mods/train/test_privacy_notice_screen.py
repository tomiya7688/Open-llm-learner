"""学習画面の機密の表示（U1316）の試験です。

確かめること:
  1. 画面の表示は既存の配信 op（utility_external_send_warning_op）を callOp で呼ぶ。
  2. 外部へ送る設定が無い時は、op の warning が空になり、画面は何も出さない。
  3. 外部へ送る設定がある時は、op の warning が data_locality の警告の文言と一致する。
  4. 画面の文言（app.js の LOCALITY_WARNING）と判定の文言（data_locality.py）が一致する。
"""

import re
import unittest
from pathlib import Path

import data_locality
from wire_external_send_warning import OP_NAME, run

# リポジトリの根（core/cmd/mods/train から四つ上）
ROOT = Path(__file__).resolve().parents[4]
APP_JS = ROOT / "gui" / "learn" / "app.js"
SERVE_MAIN = ROOT / "core" / "cmd" / "mods" / "train" / "serve_main.py"


class PrivacyNoticeScreenTest(unittest.TestCase):
    # 画面と配信 op の繋がりと、表示の文言を確かめる

    def setUp(self):
        # 画面のソースを一度だけ読む（読むだけで書き換えない）
        self.app_src = APP_JS.read_text(encoding="utf-8")

    def test_screen_calls_existing_op(self):
        # 画面が既存の配信 op を callOp で呼ぶことを確かめる
        self.assertEqual(OP_NAME, "utility_external_send_warning_op")
        self.assertIn('callOp("utility_external_send_warning_op"', self.app_src)

    def test_op_is_allowed_on_learn_screen(self):
        # 画面から呼べるように、許可リスト LEARN_OPS に入っていることを確かめる
        src = SERVE_MAIN.read_text(encoding="utf-8")
        self.assertIn('"utility_external_send_warning_op"', src)

    def test_screen_shows_notice_on_load(self):
        # 画面の起動時に、機密の表示の関数が呼ばれることを確かめる
        self.assertIn("showPrivacyNotice();", self.app_src)

    def test_screen_text_matches_judgment_text(self):
        # 画面の文言と判定の文言が同じことを確かめる
        m = re.search(r'var LOCALITY_WARNING = "([^"]*)"', self.app_src)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), data_locality.LOCALITY_WARNING)

    def test_no_external_setting_gives_empty_warning(self):
        # 外部へ送る設定が無い時は、warning が空文字で画面に何も出ない
        self.assertEqual(run({"active_settings": []}), {"warning": ""})
        self.assertEqual(run({}), {"warning": ""})

    def test_external_setting_gives_judgment_text(self):
        # 外部へ送る設定がある時は、warning が判定の警告の文言と一致することを確かめる
        self.assertEqual(run({"active_settings": ["remote_upload"]}), {"warning": data_locality.LOCALITY_WARNING})

    def test_invalid_params_are_rejected(self):
        # 不正な入力は、既存の配信 op と同じく TypeError と ValueError で拒否されることを確かめる
        with self.assertRaises(TypeError):
            run("x")
        with self.assertRaises(ValueError):
            run({"active_settings": "abc"})


if __name__ == "__main__":
    unittest.main()
