#!/usr/bin/env python3
# Issue #135 の一部：RWKV・RetNet・Mamba の状態引継ぎ試験。
# 系列を前半と後半（さらに一語だけの区間）に分け、状態を渡しながら計算した出力を連結すると、
# 全系列を一度に計算した出力と一致することを確かめる。既定の forward は状態を受け取らず、出力だけを返す。
import inspect
import unittest

import torch

# {"責務":{"STATE_FREE_PARAMS":"状態を渡さない forward の引数名の集合（状態を渡す引数が forward に増えたかを判定する基準）"}}
STATE_FREE_PARAMS = {"self", "x", "h", "mode"}

# 試験の許容誤差（分割した出力の連結と、全系列の出力の差）
TOLERANCE = 1e-4

# 試験で分ける位置（一語だけの区間と、途中の区間を含めて、畳み込みの尾や状態の受け渡しを確かめる）
SPLITS = (1, 9)

# {"責務":{"forward_params":"callable の引数名を、self を除いて返す"},"引数":{"fn":"対象の forward"},"戻り値":{"names":"引数名のリスト"},"副作用":"なし","エラー":"なし"}
def forward_params(fn):
    # 引数名だけを取り出す（既定値や型注釈は関係ない）
    return [p for p in inspect.signature(fn).parameters if p != "self"]


class StateContinuationMixin:
    # {"責務":{"StateContinuationMixin":"試験対象の arch 名・モジュール・言語モデルのクラス名をまとめ、状態引継ぎの試験を共通化する混合クラス（単独では試験を集めないよう TestCase を継がない）"},"フィールド":{"ARCH":"arch 名","MODULE":"実装のモジュール名","LM":"言語モデルのクラス名（forward_with_state を持つ）","D":"試験に使う隠れ層の次元","LAYERS":"試験に使う層の数","N_HEAD":"試験に使うヘッドの数（n_head を取る arch のみ使う）"}}
    ARCH = ""
    MODULE = ""
    LM = ""
    D = 32
    LAYERS = 2
    N_HEAD = 2

    # {"責務":{"_import_module":"arch の実装モジュールを読み込む（torch が無い環境では試験を失敗させる）"},"引数":{},"戻り値":{"module":"読み込んだモジュール"},"副作用":"モジュールの読み込み","エラー":{"ImportError":"torch が無い時（代わりの実装には切り替えない）"}}
    def _import_module(self):
        # 実装側と同じく、torch が無い時は ImportError のまま止める
        return __import__(self.MODULE)

    # {"責務":{"_build":"試験用の言語モデルを、同じ乱数の種から作って評価モードにする"},"処理":["乱数の種を固定する","言語モデルを作り、評価モードにする"],"引数":{},"戻り値":{"model":"評価モードの言語モデル"},"副作用":"乱数の状態を変える","エラー":"なし"}
    def _build(self):
        module = self._import_module()
        torch.manual_seed(1)
        model_cls = getattr(module, self.LM)
        if self.ARCH == "mamba":
            model = model_cls(self.D, self.LAYERS)
        elif self.ARCH == "rwkv":
            model = model_cls(self.D, self.LAYERS, 4)
        else:
            model = model_cls(self.D, self.LAYERS, n_head=self.N_HEAD)
        return model.eval()

    # {"責務":{"test_state_handoff_api":"言語モデルが forward_with_state(x, state=None) を持ち、既定の forward は状態を引数に取らないことを確かめる"},"処理":["言語モデルの forward_with_state に state 引数があり、既定値が None であることを確かめる","forward の引数に状態を渡す引数が増えていないことを確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":{"AssertionError":"状態の引数が無い、既定値が None でない、または forward に状態を渡す引数が増えている時"}}
    def test_state_handoff_api(self):
        module = self._import_module()
        model_cls = getattr(module, self.LM)
        params = inspect.signature(model_cls.forward_with_state).parameters
        self.assertIn("state", params)
        self.assertIsNone(params["state"].default)
        extra = [p for p in forward_params(model_cls.forward) if p not in STATE_FREE_PARAMS]
        self.assertEqual(extra, [], f"{self.ARCH}: forward に状態の引数が増えた")

    # {"責務":{"test_state_continuation":"前半・一語・後半に分けて状態を渡した出力の連結が、全系列の出力と一致することを確かめる"},"処理":["乱数の種を固定し、系列を作る","全系列を一度に計算した出力を求める","系列を SPLITS の位置で分け、状態を渡しながら順に計算する","出力の連結と全系列の出力の差が TOLERANCE 以下か確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":{"AssertionError":"連結した出力と全系列の出力の差が TOLERANCE を超える時"}}
    def test_state_continuation(self):
        model = self._build()
        torch.manual_seed(2)
        x = torch.randint(0, 256, (2, 24))
        with torch.no_grad():
            full, _ = model.forward_with_state(x)
            pieces, state = [], None
            bounds = [0, *SPLITS, x.shape[1]]
            for a, b in zip(bounds[:-1], bounds[1:]):
                out, state = model.forward_with_state(x[:, a:b], state)
                pieces.append(out)
        joined = torch.cat(pieces, dim=1)
        self.assertEqual(joined.shape, full.shape)
        diff = (joined - full).abs().max().item()
        self.assertLessEqual(diff, TOLERANCE, f"{self.ARCH}: 連結の差 {diff}")

    # {"責務":{"test_default_forward_matches_stateful_full":"既定の forward の出力が、状態を渡さない forward_with_state の出力と一致することを確かめる（既定の経路の出力は変えない）"},"処理":["同じ系列で既定の forward を計算する","状態を渡さない forward_with_state の出力と比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":{"AssertionError":"差が TOLERANCE を超える時"}}
    def test_default_forward_matches_stateful_full(self):
        model = self._build()
        torch.manual_seed(3)
        x = torch.randint(0, 256, (2, 17))
        with torch.no_grad():
            default = model(x)
            stateful, _ = model.forward_with_state(x)
        diff = (default - stateful).abs().max().item()
        self.assertLessEqual(diff, TOLERANCE, f"{self.ARCH}: 既定の出力との差 {diff}")


class TestRWKVStateContinuation(StateContinuationMixin, unittest.TestCase):
    # {"責務":{"RWKV":"rwkv_arch の状態引継ぎを確かめる試験（時間混合の直前の語・S・z と、チャネル混合の直前の語を受け渡す）"}}
    ARCH = "rwkv"
    MODULE = "rwkv_arch"
    LM = "RWKVLM"


class TestRetNetStateContinuation(StateContinuationMixin, unittest.TestCase):
    # {"責務":{"RetNet":"retnet_arch の状態引継ぎを確かめる試験（再帰形の状態 S を受け渡す）"}}
    ARCH = "retnet"
    MODULE = "retnet_arch"
    LM = "RetNetLM"


class TestMambaStateContinuation(StateContinuationMixin, unittest.TestCase):
    # {"責務":{"Mamba":"mamba_arch の状態引継ぎを確かめる試験（選択的な状態 h と、因果畳み込みの尾を受け渡す）"}}
    ARCH = "mamba"
    MODULE = "mamba_arch"
    LM = "MambaLM"


if __name__ == "__main__":
    unittest.main()
