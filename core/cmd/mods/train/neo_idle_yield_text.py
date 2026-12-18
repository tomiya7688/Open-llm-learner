# 判断: 純粋関数。副作用なし。


# {"責務":"譲る設定を優先関係の文言にする","処理":"bool 型を確認し、True なら「他の作業を優先」、False なら「学習を優先」にする","引数":{"yields":"学習が譲るか（bool）"},"戻り値":"優先関係の文言（str）","エラー":{"TypeError":"yields が bool でない"}}
def neo_idle_yield_text(yields: bool) -> str:
    # bool 以外（int の 1 や 0 を含む）は受け付けない
    if not isinstance(yields, bool):
        raise TypeError("yields は bool で指定してください")
    # 譲る時は他の作業が先、譲らない時は学習が先
    if yields:
        return "他の作業を優先"
    return "学習を優先"
