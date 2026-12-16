# 会議の決定事項の抜き出し（U4219）の試験。decision_extract.extract_decisions の抜き出しと不正入力の拒否を確かめる。
# 外部接続は使わない。
# {"責務":{"module":"extract_decisions の抜き出しと ValueError による拒否を試験する"},
#  "処理":["決定の語を含む行だけを返すことを確かめる","不正な行・目印を ValueError で拒否することを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

from decision_extract import extract_decisions


# {"責務":{"DecisionExtractTest":"会議の決定事項の抜き出しの正常系と不正入力を試験する"},
#  "フィールド":{},
#  "処理":["決定の語を含む行だけを返す","入力の順と文字列をそのまま保つ","不正な入力を ValueError にする"]}
class DecisionExtractTest(unittest.TestCase):
    # 決定の語を含む行だけを返す
    def test_決定の語を含む行だけを返す(self):
        lines = ["議題: 予算", "決定: 来月から開始", "次回は金曜", "決定しました: 担当は田中"]
        result = extract_decisions(lines, ["決定"])
        self.assertEqual(result, ["決定: 来月から開始", "決定しました: 担当は田中"])

    # 目印はどれか一つを含めば抜き出す
    def test_目印のどれかを含めば抜き出す(self):
        lines = ["結論: 延期", "メモ", "決定: 開始"]
        result = extract_decisions(lines, ["決定", "結論"])
        self.assertEqual(result, ["結論: 延期", "決定: 開始"])

    # 該当が無い場合は空の列を返す
    def test_該当が無ければ空を返す(self):
        self.assertEqual(extract_decisions(["メモ"], ["決定"]), [])

    # 不正な入力を ValueError で拒否する
    def test_不正な入力を拒否する(self):
        with self.assertRaises(ValueError):
            extract_decisions("決定", ["決定"])
        with self.assertRaises(ValueError):
            extract_decisions(["決定"], [])
        with self.assertRaises(ValueError):
            extract_decisions(["決定"], [""])
        with self.assertRaises(ValueError):
            extract_decisions(["決定", 1], ["決定"])


if __name__ == "__main__":
    unittest.main()
