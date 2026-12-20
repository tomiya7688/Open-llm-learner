#!/usr/bin/env python3
# Issue #135 の一部：RWKV・RetNet・Mamba の状態引継ぎ試験。
# 系列を前半と後半に分けて状態を渡した結果が、全系列を一度に計算した結果と一致することを確かめる。
# 現状の三つの arch は、層の forward に状態を入れる引数も、状態を返す手段も持たないため、
# 状態引継ぎの試験は書けない。その事実を各 arch のテストで skip の理由として明示する。
# 状態を渡す引数が後から加わった時は、構造の試験が失敗して知らせるので、連続性の試験を書き足す。
import inspect
import unittest

# {"責務":{"STATE_FREE_PARAMS":"状態を渡さない forward の引数名の集合（状態を渡す引数が増えたかを判定する基準）"}}
STATE_FREE_PARAMS = {"self", "x", "h", "mode"}

# 試験の許容誤差（前半と後半の連結と、全系列の出力の差）
TOLERANCE = 1e-4

# {"責務":{"forward_params":"callable の引数名を、self を除いて返す"},"引数":{"fn":"対象の forward"},"戻り値":{"names":"引数名のリスト"},"副作用":"なし","エラー":"なし"}
def forward_params(fn):
    # 引数名だけを取り出す（既定値や型注釈は関係ない）
    return [p for p in inspect.signature(fn).parameters if p != "self"]


class StateContinuationMixin:
    # {"責務":{"StateContinuationMixin":"試験対象の arch 名と、その arch に状態引継ぎが無い理由をまとめる混合クラス（単独では試験を集めないよう TestCase を継がない）"},"フィールド":{"ARCH":"arch 名","MODULE":"実装のモジュール名","SKIP_REASON":"状態引継ぎを試験できない理由"}}
    ARCH = ""
    MODULE = ""
    SKIP_REASON = ""

    # {"責務":{"_import_module":"arch の実装モジュールを読み込む（torch が無い環境では試験を失敗させる）"},"引数":{},"戻り値":{"module":"読み込んだモジュール"},"副作用":"モジュールの読み込み","エラー":{"ImportError":"torch が無い時（代わりの実装には切り替えない）"}}
    def _import_module(self):
        # 実装側と同じく、torch が無い時は ImportError のまま止める
        return __import__(self.MODULE)

    # {"責務":{"test_state_handoff_api":"状態を渡す手段の有無を確かめ、無いなら理由を付けて skip する"},"処理":["実装モジュールの公開する forward の引数を調べる","状態を受け取る引数（STATE_FREE_PARAMS 以外）があれば、連続性の試験に進む前提が崩れたと失敗させる","無ければ SKIP_REASON を理由に skip する"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":{"AssertionError":"状態を渡す引数が既に存在するのに、連続性の試験がまだ書かれていない時"}}
    def test_state_handoff_api(self):
        module = self._import_module()
        extra = []
        for name in dir(module):
            obj = getattr(module, name)
            if not inspect.isclass(obj) or obj.__module__ != module.__name__:
                continue
            forward = getattr(obj, "forward", None)
            if forward is None:
                continue
            for p in forward_params(forward):
                if p not in STATE_FREE_PARAMS:
                    extra.append(f"{name}.forward({p})")
        if extra:
            # 状態を渡す引数が増えた。連続性の試験を書いてから、この判定を更新する
            self.fail(
                f"{self.ARCH}: 状態を渡す可能性のある引数 {extra} が見つかった。"
                "test_state_continuation の連続性の試験を書き足してください"
            )
        self.skipTest(f"{self.ARCH}: 状態引継ぎの試験は未実施。理由: {self.SKIP_REASON}")


class TestRWKVStateContinuation(StateContinuationMixin, unittest.TestCase):
    # {"責務":{"RWKV":"rwkv_arch の状態引継ぎを確かめる試験"}}
    ARCH = "rwkv"
    MODULE = "rwkv_arch"
    SKIP_REASON = "RWKVTimeMix・RWKVLM の forward(x) は状態を引数に取らず、返しもしない。token shift の直前の語も渡せない"


class TestRetNetStateContinuation(StateContinuationMixin, unittest.TestCase):
    # {"責務":{"RetNet":"retnet_arch の状態引継ぎを確かめる試験"}}
    ARCH = "retnet"
    MODULE = "retnet_arch"
    SKIP_REASON = "RetentionLayer.recurrent は状態 S を 0 で始めて内部で捨てる。forward は (x, mode) だけで、状態を渡す手段が無い"


class TestMambaStateContinuation(StateContinuationMixin, unittest.TestCase):
    # {"責務":{"Mamba":"mamba_arch の状態引継ぎを確かめる試験"}}
    ARCH = "mamba"
    MODULE = "mamba_arch"
    SKIP_REASON = "MambaBlock.forward は状態 state を各 forward の中で 0 から作る。forward(h) だけで、状態を渡す手段が無い"


if __name__ == "__main__":
    unittest.main()
