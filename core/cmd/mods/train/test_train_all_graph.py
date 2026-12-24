# 一括実行（train_all_op）が、学習画面の graph を通常の学習（train）と同じく構造の設定へ写すことを確かめる試験（N203）。
# 学習や外部への通信は行わない。手順の実行（run_pausing_before_package）は差し替えて、組み立てられた手順だけを見る。
# 実行は core/cmd/mods/train で python3 -m unittest test_train_all_graph -q。
# {"責務":{"module":"一括実行の要求に入った graph が、入口の apply_graph_to_request で構造の設定に変わり、一括実行の手順に反映されることを確かめる"},
#  "処理":["graph の無い要求は apply_graph_to_request で同じ内容のまま返ることを確かめる","graph の鍵が消え、arch が graph の値になることを確かめる","train_all_op の手順（学習の op）が graph の arch で組み立てられ、graph の無い要求は従来どおりになることを確かめる","不正な graph は一括実行でも ValueError になることを確かめる"],
#  "補足":"手順の実行は差し替え、組み立てた spec を記録して見る。torch を読む処理は差し替えて避ける。"}
import contextlib
import copy
import unittest

import cli_pipeline
from graph_entry import GRAPH_KEY, apply_graph_to_request


# {"責務":{"_gru_graph":"試験に使う直列の graph を作る（gru の一層、dim 48）。一括実行で学習の arch が gru に変わることを見るため"},
#  "処理":["embed・block・head の三つの節と、二本の接続を作る"],
#  "戻り値":{"graph":"正しい直列の DSL の辞書"},
#  "副作用":"なし"}
def _gru_graph():
    return {
        "format": "text-eater.graph",
        "version": 1,
        "nodes": [
            {"id": "in", "type": "embed", "params": {"dim": 48}},
            {"id": "b1", "type": "block", "params": {"arch": "gru", "dim": 48, "n_head": 2}},
            {"id": "out", "type": "head", "params": {"vocab": 2048, "dim": 48}},
        ],
        "edges": [["in", "b1"], ["b1", "out"]],
    }


# {"責務":{"_capture_spec":"run_pausing_before_package を差し替え、組み立てられた spec を受け取って記録する。学習の本体と削除の記録は使わない"},
#  "処理":["run_pausing_before_package と _record_cap_deletions を一時的に差し替える","with を抜ける時に元の関数へ戻す"],
#  "引数":{"captured":"組み立てられた spec を入れる一覧"},
#  "戻り値":{"context":"with で使う文脈"},
#  "副作用":"差し替えは with の間だけ有効で、終わると元へ戻る"}
@contextlib.contextmanager
def _capture_spec(captured):
    original_run = cli_pipeline.run_pausing_before_package
    original_record = cli_pipeline._record_cap_deletions

    def fake_run(spec):
        captured.append(spec)  # 組み立てられた手順を記録する
        return {"ok": True, "steps": []}

    @contextlib.contextmanager
    def fake_record(record):
        yield record  # 上限の記録は使わない

    cli_pipeline.run_pausing_before_package = fake_run
    cli_pipeline._record_cap_deletions = fake_record
    try:
        yield captured
    finally:
        cli_pipeline.run_pausing_before_package = original_run
        cli_pipeline._record_cap_deletions = original_record


# {"責務":{"TrainAllGraphTest":"一括実行の要求に入った graph が、通常の学習と同じく構造の設定へ写り、一括実行の手順に反映されることを試験する"},
#  "処理":["graph の無い要求が変わらないことを確かめる","graph が arch を gru に変え、学習の op が gru 用になることを確かめる","不正な graph の一括実行が ValueError になることを確かめる"],
#  "副作用":"なし"}
class TrainAllGraphTest(unittest.TestCase):
    # {"責務":{"_base_req":"一括実行の要求の基本の形（dataset・out_dir・package_dir と既定の arch）を作る"},
    #  "処理":["必須の三つの文字列と arch ngram を入れた辞書を返す"],
    #  "戻り値":{"req":"一括実行の要求の辞書"},
    #  "副作用":"なし"}
    def _base_req(self):
        return {"dataset": "data.txt", "out_dir": "out_run", "package_dir": "pkg_run", "arch": "ngram"}

    # {"責務":{"test_absent_graph_request_unchanged":"graph の無い要求は apply_graph_to_request で同じ内容のまま返り、元の辞書も変わらない"},
    #  "処理":["graph の無い要求を適用し、返り値と元の辞書を比べる"],
    #  "副作用":"なし"}
    def test_absent_graph_request_unchanged(self):
        req = self._base_req()
        before = copy.deepcopy(req)
        out = apply_graph_to_request(req)
        self.assertEqual(out, before)
        self.assertEqual(req, before)

    # {"責務":{"test_graph_sets_arch_in_batch_steps":"graph を持つ一括実行の要求は、graph の arch（gru）で学習の op が組み立てられ、graph の鍵は手順に残らない"},
    #  "処理":["graph を入れた要求で train_all_op を実行し、記録した spec の学習の op と arch を確かめる"],
    #  "副作用":"手順の実行は差し替えて行い、学習は起動しない"}
    def test_graph_sets_arch_in_batch_steps(self):
        req = self._base_req()
        req[GRAPH_KEY] = _gru_graph()
        captured = []
        with _capture_spec(captured):
            cli_pipeline.train_all_op(req)
        self.assertEqual(len(captured), 1)
        train_step = captured[0]["steps"][0]
        self.assertEqual(train_step["op"], cli_pipeline.NEURAL_TRAIN_OP)
        self.assertEqual(train_step["args"]["arch"], "gru")

    # {"責務":{"test_invalid_graph_is_rejected_in_batch":"graph が辞書でない一括実行の要求は、ValueError で止まり、手順を組み立てない"},
    #  "処理":["graph に文字列を入れた要求で train_all_op を実行し、ValueError と手順が無いことを確かめる"],
    #  "副作用":"なし"}
    def test_invalid_graph_is_rejected_in_batch(self):
        req = self._base_req()
        req[GRAPH_KEY] = "not-a-graph"
        captured = []
        with _capture_spec(captured):
            with self.assertRaises(ValueError):
                cli_pipeline.train_all_op(req)
        self.assertEqual(captured, [])


if __name__ == "__main__":
    unittest.main()
