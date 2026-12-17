# ホスト名から、公開範囲（このマシン限り／外部に公開）を判定する純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 前後の空白は除き、大文字小文字は区別せずに判定する。localhost・127.0.0.1・::1 以外（0.0.0.0 を含む）はすべて「外部に公開」とする。

from __future__ import annotations


# このマシン限りとして扱うホスト名（小文字・空白なし）
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})

# 公開範囲の表示文字列
LOCAL_SCOPE = "このマシン限り"
PUBLIC_SCOPE = "外部に公開"


# {"責務":{"host_scope":"ホスト名から公開範囲の表示文字列を返す"},"処理":["host が str か確かめ、違えば TypeError にする","前後の空白を除き、空なら ValueError にする","小文字にし、LOCAL_HOSTS に含まれれば「このマシン限り」、含まれなければ「外部に公開」を返す"],"引数":{"host":"ホスト名（例: localhost、127.0.0.1、::1、example.com）"},"戻り値":{"scope":"「このマシン限り」または「外部に公開」"},"副作用":"なし","エラー":{"TypeError":"host が str でない時","ValueError":"host が空、または空白のみの時"},"補足":["判定は文字列の比較だけで行い、名前解決はしない"]}
def host_scope(host: str) -> str:
    # 型を確かめる
    if not isinstance(host, str):
        raise TypeError("host は str で指定してください")

    # 前後の空白を除き、空なら拒否する
    name = host.strip()
    if name == "":
        raise ValueError("host は空でない文字列で指定してください")

    # 大文字小文字を区別せずに、このマシン限りのホストか判定する
    if name.lower() in LOCAL_HOSTS:
        return LOCAL_SCOPE
    return PUBLIC_SCOPE
