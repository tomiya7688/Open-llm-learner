# neo_agent_status_label（U9196）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"エージェントの状態の表示名、未知の状態の拒否、型の検査を試験する"}}
import unittest

from neo_agent_status_label import neo_agent_status_label


class NeoAgentStatusLabelTest(unittest.TestCase):
    # 正常系: 五つの状態が表示名になる

    def test_idle_is_standby(self):
        self.assertEqual(neo_agent_status_label("idle"), "待機")

    def test_running_is_in_progress(self):
        self.assertEqual(neo_agent_status_label("running"), "実行中")

    def test_waiting_is_confirmation_wait(self):
        self.assertEqual(neo_agent_status_label("waiting"), "確認待ち")

    def test_done_is_complete(self):
        self.assertEqual(neo_agent_status_label("done"), "完了")

    def test_failed_is_failure(self):
        self.assertEqual(neo_agent_status_label("failed"), "失敗")

    # 境界: 大文字や前後の空白は対応表にないので拒否する

    def test_uppercase_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_status_label("IDLE")

    def test_padded_name_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_status_label(" idle")

    def test_empty_string_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_status_label("")

    def test_unknown_state_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_status_label("paused")

    # 型エラー: str 以外は TypeError

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_status_label(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_status_label(1)


if __name__ == "__main__":
    unittest.main()
