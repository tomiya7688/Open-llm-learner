"""書き出し（export）の計画を立てる標準ライブラリのみの モジュールです。

変換は行いません。元形式・先形式・量子化の組が固定の対応表にあるかを判定し、
対応する場合は実行順の手順を返します。ファイルの読み書きは行いません。
"""

# 対応表: (元形式, 先形式) -> 許可された量子化名の一覧
# 補足: この表はコードに固定します。実行時に変更しません。
SUPPORTED = {
    ("safetensors", "gguf"): ["q4_0", "q8_0", "f16"],
    ("pt", "safetensors"): ["f16", "bf16"],
    ("safetensors", "onnx"): ["f16"],
}

# 量子化の名前の全体集合です。none は量子化なしを表します。
QUANTS = ("q4_0", "q8_0", "f16", "bf16", "none")

# 既知の形式名（元形式と先形式の全体）です。
# 補足: 対応表から導出し、表に現れない形式名を未知として扱うために使います。
_KNOWN_FORMATS = frozenset(
    name for pair in SUPPORTED for name in pair
)


# {"責務":"書き出しの計画を立てる","処理":["入力の型を検査する","未知の名前や量子化を拒否する","対応表と照合して手順を返す"],"引数":{"source":"元形式の名前","target":"先形式の名前","quant":"量子化の名前"},"戻り値":"ok・steps・reasonを持つdict","エラー":"引数が文字列でない時にValueError"}
def plan_export(source, target, quant):
    # 引数の型を確認します。文字列以外は仕様外の入力として ValueError にします。
    for name, value in (("source", source), ("target", target), ("quant", quant)):
        if not isinstance(value, str):
            raise ValueError(f"{name} は文字列で指定してください。")

    # 未知の形式名は拒否の結果として返します（例外にはしません）。
    if source not in _KNOWN_FORMATS:
        return _refuse(f"未知の元形式です: {source}")
    if target not in _KNOWN_FORMATS:
        return _refuse(f"未知の先形式です: {target}")

    # 未知の量子化名も拒否として返します。
    if quant not in QUANTS:
        return _refuse(f"未知の量子化です: {quant}")

    # 元形式と先形式の組が対応表にあるかを確認します。
    pair = (source, target)
    if pair not in SUPPORTED:
        return _refuse(f"{source} から {target} への書き出しは対応表にありません。")

    # 量子化が、その組で許可されているかを確認します。
    if quant not in SUPPORTED[pair]:
        allowed = ", ".join(SUPPORTED[pair])
        return _refuse(
            f"{source} から {target} では量子化 {quant} は対応表にありません。"
            f"許可された量子化: {allowed}"
        )

    # 対応する組なら、読み込み・量子化・書き出しの順に手順を並べます。
    steps = [
        f"読み込み: {source}",
        f"量子化: {quant}",
        f"書き出し: {target}",
    ]
    return {"ok": True, "steps": steps, "reason": ""}


# {"責務":"拒否の結果を組み立てる","処理":["理由を含む拒否のdictを返す"],"引数":{"reason":"拒否の理由（日本語）"},"戻り値":"ok False・空のsteps・理由を持つdict","エラー":"なし"}
def _refuse(reason):
    # 拒否時は手順を空にして、理由だけを返します。
    return {"ok": False, "steps": [], "reason": reason}
