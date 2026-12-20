# wire_display_format.run の試験。種別ごとの戻り値・未知の種別・型違いの例外を確かめる。
# {"責務":{"module":"wire_display_format.run の戻り値と例外を unittest で固定する"},"処理":["bytes・seconds・number の正常系を確かめる","未知の kind と kind 欠落の ValueError を確かめる","型違いが TypeError のまま伝わることを確かめる","OP_NAME の値を確かめる"]}
import unittest

from wire_display_format import OP_NAME, run


# 表示整形の配信 op を検査するテストケースの集まり。
# {"責務":{"WireDisplayFormatTest":"run の戻り値・例外・OP_NAME を検査する"}}
class WireDisplayFormatTest(unittest.TestCase):

    # OP_NAME が仕様どおりの名前であることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_display_format_op")

    # bytes は file_size_ja の表記を text にして返す
    def test_bytes_kind(self):
        self.assertEqual(run({"kind": "bytes", "value": 0}), {"text": "0 B"})
        self.assertEqual(run({"kind": "bytes", "value": 1536}), {"text": "1.5 KB"})
        self.assertEqual(run({"kind": "bytes", "value": 1024 * 1024}), {"text": "1 MB"})

    # seconds は duration_format_ja の表記を text にして返す
    def test_seconds_kind(self):
        self.assertEqual(run({"kind": "seconds", "value": 0}), {"text": "0秒"})
        self.assertEqual(run({"kind": "seconds", "value": 3661}), {"text": "1時間1分1秒"})
        self.assertEqual(run({"kind": "seconds", "value": 90061.9}), {"text": "1日1時間1分1秒"})

    # number は format_number_group_ja の桁区切りを text にして返す
    def test_number_kind(self):
        self.assertEqual(run({"kind": "number", "value": 0}), {"text": "0"})
        self.assertEqual(run({"kind": "number", "value": 1234567}), {"text": "1,234,567"})
        self.assertEqual(run({"kind": "number", "value": -1000}), {"text": "-1,000"})

    # 戻り値は text だけを持つ dict である
    def test_result_shape(self):
        result = run({"kind": "number", "value": 42})
        self.assertEqual(list(result.keys()), ["text"])
        self.assertIsInstance(result["text"], str)

    # 未知の kind は ValueError にする
    def test_unknown_kind_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"kind": "percent", "value": 10})

    # kind が無い・文字列でない時も未知の種別として ValueError にする
    def test_missing_or_non_string_kind_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"value": 10})
        with self.assertRaises(ValueError):
            run({"kind": None, "value": 10})
        with self.assertRaises(ValueError):
            run({"kind": ["bytes"], "value": 10})

    # bytes に文字列を渡すと、整形関数の TypeError がそのまま伝わる
    def test_bytes_type_error_propagates(self):
        with self.assertRaises(TypeError):
            run({"kind": "bytes", "value": "1024"})

    # number に小数や bool を渡すと TypeError がそのまま伝わる
    def test_number_type_error_propagates(self):
        with self.assertRaises(TypeError):
            run({"kind": "number", "value": 1.5})
        with self.assertRaises(TypeError):
            run({"kind": "number", "value": True})

    # seconds に文字列を渡すと TypeError がそのまま伝わり、負数は ValueError のまま伝わる
    def test_seconds_errors_propagate(self):
        with self.assertRaises(TypeError):
            run({"kind": "seconds", "value": "10"})
        with self.assertRaises(ValueError):
            run({"kind": "seconds", "value": -1})


if __name__ == "__main__":
    unittest.main()
