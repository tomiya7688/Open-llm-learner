# 学習済みモデルの説明文（配布用の Markdown）を作る（U3203）。純粋な関数のみで、外部への通信やファイルの読み書きはしない。
import math

# 説明文の末尾に固定で入れる注意文
NOTICE = "この説明文は学習の設定と評価から自動で作られています。利用の前に確かめてください。"


# {"責務":{"_check_config":"config が dict で、name が空でない str であることを確かめ、前後の空白を除いた name を返す"},
#  "処理":["config が dict か確かめる","name が str で、空白を除いて空でないか確かめる","前後の空白を除いた name を返す"],
#  "引数":{"config":"学習の設定（dict）"},"戻り値":{"name":"前後の空白を除いたモデル名"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"config が dict でない、または name が空・str でない"}}
def _check_config(config):
    # 設定は dict でなければならない
    if not isinstance(config, dict):
        raise ValueError("config は dict である必要があります")
    name = config.get("name")
    # モデル名は空でない文字列でなければならない
    if not isinstance(name, str) or not name.strip():
        raise ValueError("name は空でない文字列である必要があります")
    return name.strip()


# {"責務":{"_optional_text":"任意の項目の文字列を、前後の空白を除いて返す。無い・空・str でない時は空文字列"},
#  "処理":["キーの値が str か確かめる","str なら前後の空白を除く","空白だけなら空文字列にする"],
#  "引数":{"config":"学習の設定（dict）","key":"取り出す項目のキー"},"戻り値":{"text":"項目の文字列（無ければ空文字列）"},
#  "副作用":{"対象":"なし"},"エラー":"なし",
#  "補足":["str でない値は無いものとして扱い、説明文に出さない"]}
def _optional_text(config, key):
    value = config.get(key)
    # str でない値や空白だけの値は出さない
    if not isinstance(value, str):
        return ""
    return value.strip()


# {"責務":{"_check_metrics":"評価結果が dict で、キーが str、値が有限の数（bool 不可）であることを確かめ、キーの昇順の (キー, 値) の列を返す"},
#  "処理":["metrics が dict か確かめる","各キーが str か確かめる","各値が bool でない int か float で、float なら NaN と無限大でないか確かめる","キーの昇順に並べて返す"],
#  "引数":{"metrics":"評価結果（dict）"},"戻り値":{"items":"キーの昇順の (キー, 値) の list"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"metrics が dict でない、キーが str でない、値が数でない（bool を含む）、または NaN・無限大"}}
def _check_metrics(metrics):
    # 評価結果は dict でなければならない
    if not isinstance(metrics, dict):
        raise ValueError("metrics は dict である必要があります")
    items = []
    for key, value in metrics.items():
        # キーは文字列でなければ並べられず、表示もできない
        if not isinstance(key, str):
            raise ValueError("metrics のキーは str である必要があります")
        # bool は数として扱わない
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("metrics の値は数（int か float、bool 不可）である必要があります")
        # NaN と無限大は評価の値として表示しない
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("metrics の値は NaN や無限大であってはなりません")
        items.append((key, value))
    items.sort(key=lambda pair: pair[0])
    return items


# {"責務":{"_format_value":"評価の値を表示用の文字列にする。float は小数第四位まで、int はそのまま"},
#  "処理":["float なら小数第四位まで固定の書式にする","それ以外は str() で文字列にする"],
#  "引数":{"value":"表示する値（int か float）"},"戻り値":{"text":"表示用の文字列"},
#  "副作用":{"対象":"なし"},"エラー":"なし"}
def _format_value(value):
    # 小数は第四位まで、整数はそのまま出す
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


# {"責務":{"build_model_card":"学習の設定と評価結果から、配布用の Markdown の説明文を作る（U3203）"},
#  "処理":["config と metrics を確かめ、name を得る","概要（ベース・学習方法）、評価（キーの昇順）、データ（データの説明）の行を作る","先頭に「# name」を置き、概要・評価・データ・注意の節を順に続ける","注意には固定の文を入れる"],
#  "引数":{"config":"学習の設定（dict）。使うキーは name（必須）・base・method・data_note（任意）","metrics":"評価結果（dict）。値は int か float（bool・NaN・無限大は不可）"},
#  "戻り値":{"markdown":"説明文の Markdown（末尾は改行 1 つ）"},
#  "副作用":{"対象":"なし"},
#  "エラー":{"ValueError":"config が dict でない、name が空・str でない、metrics が dict でない、値が数でない（bool を含む）、または NaN・無限大"},
#  "補足":["config の他のキーは無視し、個人情報になりうる値を出さない","概要・評価・データの節は、中身が無くても見出しは出す","評価の値は float なら小数第四位まで、int はそのまま"]}
def build_model_card(config, metrics):
    # 先に入力を確かめ、不正なら何も作らない
    name = _check_config(config)
    rows = _check_metrics(metrics)

    # 概要: 無いキーの行は出さない
    overview = []
    base = _optional_text(config, "base")
    if base:
        overview.append(f"- ベース: {base}")
    method = _optional_text(config, "method")
    if method:
        overview.append(f"- 学習の方法: {method}")

    # 評価: キーの昇順で「- キー: 値」
    evaluation = [f"- {key}: {_format_value(value)}" for key, value in rows]

    # データ: 説明文があれば本文として出す
    data_note = _optional_text(config, "data_note")
    data = [data_note] if data_note else []

    sections = [
        ("## 概要", overview),
        ("## 評価", evaluation),
        ("## データ", data),
        ("## 注意", [NOTICE]),
    ]

    # 先頭は見出し、各節は空行で区切る
    out = [f"# {name}"]
    for heading, body in sections:
        out.append("")
        out.append(heading)
        if body:
            out.append("")
            out.extend(body)
    return "\n".join(out) + "\n"
