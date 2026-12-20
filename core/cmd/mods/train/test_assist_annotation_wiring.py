# 補足説明の挿入位置の op（W10・utility_annotation_position）の試験。
# 正常系の結果、不正入力で trainer.InputError になること、LEARN_OPS と OPS の両方に名前があり、serve_main の登録で呼べることを確かめる。
# {"責務":{"test_assist_annotation_wiring":"op を部品の関数の結果と、学習の要求の許可リスト（LEARN_OPS）と登録（OPS）の両方で確かめる"},
#  "処理":["正しい要求で呼び、部品と同じ結果になることを確かめる","不正入力を一件ずつ渡し、trainer.InputError になることを確かめる","LEARN_OPS と OPS の名前の一致を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import annotation_position  # noqa: E402
import assist_ops9  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

# op の名前
NAME = "utility_annotation_position"


# AssistAnnotationWiringTest
# {"責務":"op の正常系・不正入力・許可リストと登録の一致を検査する","処理":"各テストが要求を組み、戻り値または例外を確かめる","副作用":"なし","補足":"実行は cd core/cmd/mods/train && python3 -m unittest test_assist_annotation_wiring -q。"}
class AssistAnnotationWiringTest(unittest.TestCase):

    # 語の終わりの直後が位置になり、部品の結果と同じ列で items に入ることを確かめる。
    def test_annotation_position_op(self):
        text = "猫が好きです。犬も好きです。"
        result = assist_ops9.utility_annotation_position_op({"text": text, "terms": ["猫", "犬"]})
        self.assertEqual(result, {"items": annotation_position.pick_annotation_positions(text, ["猫", "犬"])})
        self.assertEqual(result, {"items": [{"term": "猫", "position": 1}, {"term": "犬", "position": 8}]})

    # 本文に無い語は除かれ、語が無ければ空の列になることを確かめる。
    def test_annotation_position_op_missing_and_empty(self):
        self.assertEqual(
            assist_ops9.utility_annotation_position_op({"text": "猫", "terms": ["魚"]}),
            {"items": []},
        )
        self.assertEqual(
            assist_ops9.utility_annotation_position_op({"text": "猫", "terms": []}),
            {"items": []},
        )

    # 文字列でない本文、列でない語、文字列でない語、空文字列の語が trainer.InputError になることを確かめる。
    def test_annotation_position_op_rejects_bad_input(self):
        bad_requests = [
            {"text": 1, "terms": ["猫"]},
            {"text": "猫", "terms": "猫"},
            {"text": "猫", "terms": [1]},
            {"text": "猫", "terms": [""]},
            {"terms": ["猫"]},
            {"text": "猫"},
        ]
        for req in bad_requests:
            with self.subTest(req=req):
                with self.assertRaises(trainer.InputError):
                    assist_ops9.utility_annotation_position_op(req)

    # 名前が学習の要求の許可リスト（LEARN_OPS）と登録（OPS）の両方にあり、serve_main の登録の形で呼べることを確かめる。
    def test_name_is_allowed_and_registered(self):
        self.assertIn(NAME, serve_main.LEARN_OPS)
        self.assertIn(NAME, assist_ops9.OPS)
        # 同じ OPS には対訳の統計・画像のクラス名の検査・推論時学習の上限・検索用の語句の正規化・段落の分割・画像生成の指示文の op も並ぶため、全部の名前が揃うことを確かめる
        self.assertEqual(
            set(assist_ops9.OPS),
            {
                NAME,
                "utility_pair_stats",
                "utility_label_check",
                "utility_time_window_check",
                "utility_search_normalize",
                "utility_paragraph_split",
                "utility_image_prompt",
                # 第十六陣（W16〜W19）の七つの op（test_utility_wiring_round16 で個別に試験する）
                "utility_evacuation_plan",
                "utility_rule_table_check",
                "utility_bad_text",
                "utility_length_histogram",
                "utility_checkpoint_keep",
                "utility_proofread_priority",
                "utility_image_size",
            },
        )
        # serve_main と同じ登録の形（setdefault）で trainer.OPS に入れ、そこから呼べることを確かめる
        trainer.OPS.setdefault(NAME, assist_ops9.OPS[NAME])
        self.assertIs(trainer.OPS[NAME], assist_ops9.OPS[NAME])


if __name__ == "__main__":
    unittest.main()
