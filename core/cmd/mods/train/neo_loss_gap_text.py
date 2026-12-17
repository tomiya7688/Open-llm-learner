# 判断: 学習と検証の損失は int または float（bool 不可）とする。負・nan・inf は ValueError。差の絶対値が 0.005 未満は「ほぼ同じ」とし、符号は 検証 − 学習 で決める。
import math


# {"責務": "学習の損失と検証の損失の差を、日本語の一行にする", "処理": "入力を検査し、検証から学習を引いた差が 0.005 未満なら「ほぼ同じ」、正なら「高い」、負なら「低い」の形で小数 2 桁の文字列にする", "引数": {"train_loss": "学習の損失。0 以上の int または float（bool は不可）", "val_loss": "検証の損失。0 以上の int または float（bool は不可）"}, "戻り値": "「学習より 0.12 高い」「学習より 0.05 低い」「ほぼ同じ」のいずれかの文字列", "エラー": {"TypeError": "どちらかが int でも float でもない、または bool", "ValueError": "どちらかが負、nan、inf"}}
def loss_gap_text(train_loss: float, val_loss: float) -> str:
    # 両方の値を検査する。bool は数値として扱わない
    _require_non_negative_number(train_loss, "train_loss")
    _require_non_negative_number(val_loss, "val_loss")
    # 差は 検証 − 学習 で取る。正なら検証の方が高い
    diff = val_loss - train_loss
    # 0.005 未満は小数 2 桁で 0.00 になるため、符号を付けずに「ほぼ同じ」と言い切る
    if abs(diff) < 0.005:
        return "ほぼ同じ"
    # 符号で「高い」「低い」を分ける。低い側は絶対値に直してから表示する
    if diff > 0:
        return f"学習より {diff:.2f} 高い"
    return f"学習より {-diff:.2f} 低い"


# {"責務": "損失の値が 0 以上の int または float であることを確かめる", "処理": "bool と数値以外は TypeError、nan・inf と負の値は ValueError にする", "引数": {"value": "検査する損失", "name": "エラー文に出す引数名"}, "戻り値": "なし（問題がなければ何もしない）", "エラー": {"TypeError": "value が int/float でない、または bool", "ValueError": "value が負、nan、inf"}}
def _require_non_negative_number(value, name: str) -> None:
    # bool は int の仲間だが、損失として扱うと誤りが隠れるため除外する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は int または float で指定してください")
    # nan と inf は差が意味を持たないため拒否する
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name} は有限な値である必要があります")
    # 損失は 0 以上が前提なので、負の値は範囲外として拒否する
    if value < 0:
        raise ValueError(f"{name} は 0 以上である必要があります")
