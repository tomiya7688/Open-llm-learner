# 補助機能の第十三陣の四つの op（utility_modelfile・utility_model_card_md・utility_lr_pick・utility_stability）の試験。
# 各 op の正常系を一件、入力の誤りで trainer.InputError になることを一件ずつ確かめ、LEARN_OPS と OPS の両方に名前があることを確かめる。
# {"責務":{"test_assist_ops5":"四つの op を部品の関数の結果と、学習の要求の許可リスト（LEARN_OPS）と登録（OPS）の両方で確かめる"},
#  "処理":["各 op を正しい要求で呼び、結果の値を確かめる","各 op に入力の誤りを一件ずつ渡し、trainer.InputError になることを確かめる","LEARN_OPS と OPS の名前の一致を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops3  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

# 第十三陣の四つの op の名前
NAMES = ("utility_modelfile", "utility_model_card_md", "utility_lr_pick", "utility_stability")

# 正常系の要求（op の名前 → 要求）
NORMAL = {
    "utility_modelfile": {
        "gguf_path": "/models/out.gguf",
        "system_prompt": "簡潔に答えてください",
        "parameters": {"temperature": 0.7, "num_ctx": 2048},
    },
    "utility_model_card_md": {
        "info": {
            "name": "my-model",
            "base_model": "gpt2",
            "purpose": "短い文の作成",
            "data_summary": "社内の文例 1000 件",
            "limits": "長文には向かない",
        },
    },
    "utility_lr_pick": {
        "candidates": [0.001, 0.0003, 0.003],
        "scores": {"0.001": 0.42, "0.0003": 0.37, "0.003": 0.9},
    },
    "utility_stability": {"outputs": ["はい、できます", "はい、できます。", "はい"]},
}

# 入力の誤り（op の名前 → 誤った要求）。どれも trainer.InputError になる
BAD = {
    "utility_modelfile": {"gguf_path": "   "},
    "utility_model_card_md": {"info": ["name"]},
    "utility_lr_pick": {"candidates": [], "scores": {"0.001": 0.4}},
    "utility_stability": {"outputs": "はい"},
}


# {"責務":{"Assist5Test":"第十三陣の四つの op の正常系・入力の誤り・名前の登録を確かめる"}}
class Assist5Test(unittest.TestCase):

    # {"責務":{"test_normal_call":"各 op に正しい要求を渡すと、部品の結果の形になることを確かめる"},
    #  "処理":["Modelfile は FROM・SYSTEM・PARAMETER の行を含むことを確かめる","モデルカードは見出しを含むことを確かめる","lr_pick は最良の学習率を選ぶことを確かめる","stability は安定の判定と長さを確かめる"],
    #  "引数":{},"戻り値":[]}
    def test_normal_call(self):
        text = assist_ops3.utility_modelfile_op(NORMAL["utility_modelfile"])["text"]
        self.assertIn("FROM /models/out.gguf\n", text)
        self.assertIn('SYSTEM """簡潔に答えてください"""', text)
        self.assertIn("PARAMETER temperature 0.7", text)
        self.assertTrue(text.endswith("\n"))

        md = assist_ops3.utility_model_card_md_op(NORMAL["utility_model_card_md"])["markdown"]
        self.assertTrue(md.startswith("# my-model"))
        self.assertIn("## 制限", md)

        pick = assist_ops3.utility_lr_pick_op(NORMAL["utility_lr_pick"])
        self.assertEqual(pick["best_lr"], 0.0003)
        self.assertEqual(pick["scores"]["0.003"], 0.9)

        stab = assist_ops3.utility_stability_op(NORMAL["utility_stability"])
        self.assertEqual(stab, {"empty": 0, "max_len": 8, "min_len": 2, "ok": False})

    # {"責務":{"test_input_error_each":"各 op に入力の誤りを渡すと、trainer.InputError になることを確かめる"},
    #  "処理":["BAD の要求を op ごとに呼び、InputError を得るか確かめる"],"引数":{},"戻り値":[]}
    def test_input_error_each(self):
        for name in NAMES:
            with self.subTest(op=name):
                with self.assertRaises(trainer.InputError):
                    assist_ops3.OPS[name](BAD[name])

    # {"責務":{"test_registered":"四つの op が OPS と LEARN_OPS の両方にあることを確かめる"},
    #  "処理":["NAMES の各名前が assist_ops3.OPS と serve_main.LEARN_OPS にあるか確かめる"],"引数":{},"戻り値":[]}
    def test_registered(self):
        for name in NAMES:
            with self.subTest(op=name):
                self.assertIn(name, assist_ops3.OPS)
                self.assertIn(name, serve_main.LEARN_OPS)


if __name__ == "__main__":
    unittest.main()
