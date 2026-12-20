#!/usr/bin/env python3
# 表示用の整形（バイト数・秒数・数値の桁区切り）を配信 op として公開する。外部接続・ファイル入出力は行わない。
# {"責務":{"module":"種別 kind で整形関数を選び、表示用の text を返す配信 op を定義する"},"処理":["kind が bytes・seconds・number のどれかを確かめる","対応する整形関数へ value をそのまま渡す","整形結果を {\"text\": s} にして返す"],"引数":{"params":"kind と value を持つ dict"},"戻り値":{"dict":"{\"text\": 整形後の文字列} の dict"},"エラー":{"ValueError":"kind が未知の時","TypeError":"value の型が整形関数の要求と違う時（型違いは変換せずそのまま伝える）"},"補足":["OP_NAME は配信経路の名前。OPS への登録は親が行う","各整形関数は既存モジュールの純粋関数を呼ぶだけで、ここでは変換しない"]}

from file_size_ja import format_file_size_ja
from duration_format_ja import format_duration_ja
from number_group_ja import format_number_group_ja


# 配信 op の名前。OPS への登録に使う。
OP_NAME = "utility_display_format_op"

# 種別と整形関数の対応表。キーは params の kind と一致させる。
# {"責務":{"_FORMATTERS":"kind 文字列から整形関数への対応を保持する"}}
_FORMATTERS = {
    "bytes": format_file_size_ja,
    "seconds": format_duration_ja,
    "number": format_number_group_ja,
}


# {"責務":{"run":"kind に応じた整形関数で value を整形し、表示用の text を dict で返す"},
#  "処理":["params から kind と value を取り出す","kind を対応表で引き、無ければ ValueError にする","整形関数へ value を渡し、戻り値を text として包む"],
#  "引数":{"params":"kind（bytes・seconds・number のいずれか）と value を持つ dict"},
#  "戻り値":{"dict":"{\"text\": 整形後の文字列}"},
#  "エラー":{"ValueError":"kind が bytes・seconds・number のどれでもない時","TypeError":"value の型が整形関数の要求と違う時（そのまま伝える）"},
#  "補足":["副作用はなく、params は変更しない","負数や非有限値などの値域の検査は整形関数に任せる"]}
def run(params: dict) -> dict:
    # kind と value を取り出す。kind が無ければ未知の種別として扱う。
    kind = params.get("kind")
    value = params.get("value")

    # 対応表に無い kind は未知の種別として拒否する。
    # 文字列以外（None や list など）は対応表を引く前に未知の種別として扱う。
    formatter = _FORMATTERS.get(kind) if isinstance(kind, str) else None
    if formatter is None:
        raise ValueError(f"未知の kind です: {kind!r}")

    # 型違いや値域外の例外は変換せず、そのまま呼び出し元へ伝える。
    text = formatter(value)
    return {"text": text}
