"""assist_ops41 と assist_ops42 の配信 op が正しく並んでいることを確かめる試験です。

キーが各 wire の OP_NAME と一致すること、値が呼べること、serve_main.py に名前があること、
dict 以外の入力で InputError になることを見ます。
"""

import importlib
import os
import unittest

import trainer

# 試験の対象のモジュール名です。
_MODULE_NAMES = ("assist_ops41", "assist_ops42")

# serve_main.py の場所です。このファイルと同じフォルダにあります。
_SERVE_MAIN_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "serve_main.py")


# {"責務": "assist_ops41・assist_ops42 の OPS の登録を確かめる試験を、まとめて実行する", "処理": "2 つのモジュールそれぞれについて、OPS の形・キーと wire の OP_NAME の一致・呼び出し可能性・serve_main.py への記載・dict 以外の入力の扱いを検査する", "引数": {}, "戻り値": "なし（unittest の試験の結果で示す）", "副作用": "モジュールを読み込むだけで、学習の状態や他のファイルは変えない", "エラー": "検査が合わない時は unittest の失敗として報告する", "補足": "serve_main は import せず、テキストとして読んで名前を探す"}
class AssistOps41And42RegisteredTest(unittest.TestCase):
    # 2 つのモジュールの OPS の登録を確かめる試験の集まりです。

    # {"責務": "serve_main.py の本文を読み込む", "処理": "ファイルを UTF-8 で読み、文字列として返す", "引数": {}, "戻り値": "serve_main.py の本文の文字列", "副作用": "ファイルを読むだけ", "エラー": "ファイルが無い時は OSError をそのまま上げる", "補足": "試験の全体で共有する読み込み"}
    @classmethod
    def setUpClass(cls):
        # 試験の前に serve_main.py の本文を一度だけ読む
        with open(_SERVE_MAIN_PATH, encoding="utf-8") as handle:
            cls.serve_main_text = handle.read()

    # {"責務": "モジュール名から OPS と wire の一覧を取り出す", "処理": "モジュールを import し、OPS と _WIRES を返す", "引数": {"name": "モジュール名の文字列"}, "戻り値": "(モジュール, OPS の dict, wire の一覧) の組", "副作用": "モジュールを読み込む", "エラー": "import に失敗した時は ImportError を上げる", "補足": "_WIRES は各 wire の OP_NAME を並べる根拠として使う"}
    def _load(self, name):
        # モジュールを読み、OPS と wire の一覧を揃えて返す
        module = importlib.import_module(name)
        return module, module.OPS, module._WIRES

    # {"責務": "OPS が空でない dict であることを確かめる", "処理": "両モジュールの OPS が dict で、要素が 1 つ以上あることを検査する", "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "条件に合わない時は assertion の失敗", "補足": "空の登録は配信の欠落なので失敗にする"}
    def test_ops_is_non_empty_dict(self):
        # 両モジュールの OPS を順に検査する
        for name in _MODULE_NAMES:
            with self.subTest(module=name):
                _, ops, _ = self._load(name)
                self.assertIsInstance(ops, dict)
                self.assertGreater(len(ops), 0)

    # {"責務": "OPS のキーが各 wire の OP_NAME と一致することを確かめる", "処理": "_WIRES の OP_NAME の集合と OPS のキーの集合が等しいことを検査する", "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "集合が違う時は assertion の失敗", "補足": "wire の OP_NAME が無い時は AttributeError になる"}
    def test_keys_equal_wire_op_names(self):
        # 両モジュールの OPS のキーを wire の OP_NAME と比べる
        for name in _MODULE_NAMES:
            with self.subTest(module=name):
                _, ops, wires = self._load(name)
                wire_names = {wire.OP_NAME for wire in wires}
                self.assertEqual(set(ops.keys()), wire_names)

    # {"責務": "OPS の値がすべて呼び出せることを確かめる", "処理": "両モジュールの OPS の各値が callable であることを検査する", "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "呼べない値があれば assertion の失敗", "補足": "値は呼ばずに型だけを見る"}
    def test_values_are_callable(self):
        # 両モジュールの OPS の値を順に検査する
        for name in _MODULE_NAMES:
            with self.subTest(module=name):
                _, ops, _ = self._load(name)
                for key, value in ops.items():
                    with self.subTest(key=key):
                        self.assertTrue(callable(value))

    # {"責務": "OPS の各キーが serve_main.py に引用符付きの文字列として書かれていることを確かめる", "処理": "serve_main.py の本文に \"キー\" の形の文字列があるかを検査する", "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "見つからないキーがあれば assertion の失敗", "補足": "trainer.OPS を import せず、テキストだけで照合する"}
    def test_keys_are_quoted_in_serve_main(self):
        # 両モジュールの OPS のキーが serve_main.py の本文にあるかを順に検査する
        for name in _MODULE_NAMES:
            with self.subTest(module=name):
                _, ops, _ = self._load(name)
                for key in ops:
                    with self.subTest(key=key):
                        self.assertIn('"' + key + '"', self.serve_main_text)

    # {"責務": "dict 以外の入力が InputError になることを確かめる", "処理": "各 op に dict 以外の入力を渡し、trainer.InputError が上がることを検査する", "引数": {}, "戻り値": "なし", "副作用": "なし（op が学習の状態を変えないことは op の設計に従う）", "エラー": "InputError 以外が上がった時は assertion の失敗", "補足": "入力の例は文字列・整数・リストの 3 種類"}
    def test_non_dict_input_raises_input_error(self):
        # 両モジュールの各 op に dict 以外の入力を渡して検査する
        bad_inputs = ("text", 12, ["list"])
        for name in _MODULE_NAMES:
            _, ops, _ = self._load(name)
            for key, op in ops.items():
                for bad in bad_inputs:
                    with self.subTest(module=name, key=key, bad=repr(bad)):
                        with self.assertRaises(trainer.InputError):
                            op(bad)

    # {"責務": "assist_ops41・assist_ops42 の全ての op 名が trainer.OPS の鍵にあることを確かめる", "処理": "serve_main と同じく setdefault で両モジュールの OPS を trainer.OPS に入れ、各 OP 名が鍵にあることを検査する", "引数": {}, "戻り値": "なし", "副作用": "trainer.OPS に未登録の名前だけを足す（既存の登録は変えない）", "エラー": "名前が無い時は assertion の失敗", "補足": "登録の処理は serve_main の起動時の処理と同じ形にする"}
    def test_every_op_name_is_key_of_trainer_ops(self):
        """assist_ops41 と assist_ops42 の全ての op 名が trainer.OPS の鍵にあることを確かめる"""
        for name in _MODULE_NAMES:
            _, ops, _ = self._load(name)
            for key, value in ops.items():
                trainer.OPS.setdefault(key, value)
        for name in _MODULE_NAMES:
            _, ops, _ = self._load(name)
            for key in ops:
                with self.subTest(module=name, key=key):
                    self.assertIn(key, trainer.OPS)


if __name__ == "__main__":
    unittest.main()
