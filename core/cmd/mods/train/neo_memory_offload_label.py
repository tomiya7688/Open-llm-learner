# 判断: メモリの扱いは keep・offload・drop の 3 種のみ受け付ける。文字列以外は TypeError、文字列でも 3 種以外は仕様どおり ValueError とする。大文字小文字の揺れは受け付けない。


# {"責務": "メモリの扱いの英語表記を日本語の表示名にする", "処理": "型を確認し、keep を常駐、offload を退避、drop を破棄に対応づけて返す", "引数": {"mode": "メモリの扱い。keep・offload・drop のいずれかの str"}, "戻り値": "「常駐」「退避」「破棄」のいずれかの文字列", "エラー": {"TypeError": "mode が str でない", "ValueError": "mode が keep・offload・drop のいずれでもない"}}
def neo_memory_offload_label(mode: str) -> str:
    # 対応表は表示名を一箇所にまとめる
    labels = {
        "keep": "常駐",
        "offload": "退避",
        "drop": "破棄",
    }
    # 型を先に確認する
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 対応のない値は受け付けない
    if mode not in labels:
        raise ValueError("mode は keep・offload・drop のいずれかで指定してください")
    return labels[mode]
