# 言語処理の構造の一覧（2017〜2025）。実装の有無と発表年を、学習の画面と試験から同じ表で参照する。
# 判断: 実装済みの欄は、学習の arch として実際に動く名前だけを true にする（未実装は false）
# 判断: 名前は一覧の表記に合わせ、大文字と小文字を区別しない

from __future__ import annotations

# {"責務":{"ARCHS":"構造の一覧（名前・発表年・特徴・実装の有無）を保持する"},
#  "処理":["名前と発表年と特徴と実装の有無を、表の順に並べた辞書の配列にする"],
#  "引数":{},"戻り値":"なし（定数）","副作用":"なし","エラー":"なし",
#  "補足":["実装の有無は、学習の arch の値と一致する名前だけを true にする"]}
ARCHS = (
    {"name": "Transformer", "year": 2017, "feature": "Attention による文脈処理", "implemented": True, "arch_key": "transformer"},
    {"name": "S4", "year": 2021, "feature": "状態空間モデルによる長文処理", "implemented": True, "arch_key": "s4"},
    {"name": "Hyena", "year": 2023, "feature": "長距離畳み込み演算", "implemented": True, "arch_key": "hyena"},
    {"name": "RWKV", "year": 2023, "feature": "RNN と線形 Attention の融合", "implemented": False, "arch_key": ""},
    {"name": "RetNet", "year": 2023, "feature": "並列処理と再帰処理の両立", "implemented": False, "arch_key": ""},
    {"name": "Mamba", "year": 2023, "feature": "選択的状態空間モデル", "implemented": False, "arch_key": ""},
    {"name": "xLSTM", "year": 2024, "feature": "LSTM の抜本的な改良", "implemented": False, "arch_key": ""},
    {"name": "Mamba-2", "year": 2024, "feature": "状態空間モデルの演算効率改善", "implemented": False, "arch_key": ""},
    {"name": "TTT", "year": 2024, "feature": "推論中に内部記憶を学習", "implemented": False, "arch_key": ""},
    {"name": "Gated DeltaNet", "year": 2024, "feature": "ゲート付きの記憶更新", "implemented": False, "arch_key": ""},
    {"name": "Titans", "year": 2025, "feature": "ニューラル長期記憶", "implemented": False, "arch_key": ""},
    {"name": "RWKV-7", "year": 2025, "feature": "高度な動的状態更新", "implemented": False, "arch_key": ""},
    {"name": "H-Net", "year": 2025, "feature": "動的な文字列分割と階層処理", "implemented": False, "arch_key": ""},
)


# {"責務":{"find_arch":"名前から構造の行を探す"},
#  "処理":["大文字と小文字を区別せずに一致する行を返す","無ければ None を返す"],
#  "引数":{"name":"構造の名前（文字列）"},
#  "戻り値":"一致した構造の辞書、無ければ None",
#  "副作用":"なし",
#  "エラー":{"TypeError":"name が文字列でない時"},
#  "補足":["一覧は変えず、参照だけを行う"]}
def find_arch(name) -> dict | None:
    if not isinstance(name, str):
        raise TypeError("name は文字列で指定してください")
    key = name.strip().lower()
    for row in ARCHS:
        if row["name"].lower() == key:
            return dict(row)
    return None
