# neo_call の学習操作への登録（Z141）の試験。LEARN_OPS に入っていること、serve の登録の行があること、許可・拒否の応答を確かめる。標準ライブラリの unittest だけを使う。
# {"責務":"neo_call を学習の許可リスト（LEARN_OPS）と op の登録に入れた結果を試験する","処理":["LEARN_OPS に neo_call があり、名前が重複しないことを見る","serve_main の登録の行を見る","登録と同じ関数で許可された名前と許可外の名前を呼ぶ"],"引数":{},"戻り値":{},"副作用":{"ファイル":"serve_main.py を読むだけ"}}
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import neo_call_op  # noqa: E402
import serve_main  # noqa: E402


class NeoCallServeTest(unittest.TestCase):
    # {"責務":"neo_call の学習操作への登録と応答を試験する","引数":{},"戻り値":{},"副作用":{}}

    # {"責務":"LEARN_OPS に neo_call が入り、名前が重複しないことを確かめる","処理":["LEARN_OPS に neo_call があるか見る","LEARN_OPS の件数と集合の件数を比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_neo_call_in_learn_ops(self):
        # 学習画面から POST /ops/neo_call で呼べるように許可リストに入っていること
        self.assertIn("neo_call", serve_main.LEARN_OPS)
        self.assertEqual(len(serve_main.LEARN_OPS), len(set(serve_main.LEARN_OPS)))

    # {"責務":"serve の登録の行が neo_call_op.neo_call を trainer.OPS に登録していることを確かめる","処理":["serve_main.py の文字列に登録の行があるか見る"],"引数":{},"戻り値":{},"副作用":{"ファイル":"serve_main.py を読むだけ"}}
    def test_neo_call_registered_in_serve(self):
        # 登録は with_ops の中の setdefault で行うため、そのファイルの文字列を見る
        source = pathlib.Path(serve_main.__file__).read_text(encoding="utf-8")
        self.assertIn('trainer.OPS.setdefault("neo_call", neo_call_op.neo_call)', source)

    # {"責務":"許可された名前は結果の値を返すことを確かめる","処理":["neo_elapsed_text を neo_call で呼び、値を見る"],"引数":{},"戻り値":{},"副作用":{}}
    def test_allowed_name_returns_value(self):
        # 登録されるのと同じ関数で、許可リストの neo_elapsed_text を呼ぶ
        result = neo_call_op.neo_call({"op": "neo_call", "name": "neo_elapsed_text", "args": [3661]})
        self.assertEqual(result, {"ok": True, "value": "01:01:01"})

    # {"責務":"許可外の名前は not_allowed の拒否になることを確かめる","処理":["neo_call を名前にして呼び、error を見る"],"引数":{},"戻り値":{},"副作用":{}}
    def test_disallowed_name_is_rejected(self):
        # 許可リストにない名前は呼ばずに拒否のエラーを返す
        result = neo_call_op.neo_call({"op": "neo_call", "name": "neo_call", "args": []})
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"], "not_allowed")


if __name__ == "__main__":
    unittest.main()
