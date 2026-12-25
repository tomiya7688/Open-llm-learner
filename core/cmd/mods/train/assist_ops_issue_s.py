# Issue #149 の関係演算（適用と平均差からの関係推定）を、要求の辞書から呼べる op として登録する入口。
# {"責務":"関係演算の二つの関数を要求の辞書から呼べる op にまとめる。学習の状態や資源には触れない","処理":["要求が辞書かを検査する","必要な項目を取り出し、不足があれば ValueError にする","issue149_relation の関数に渡し、結果を辞書にして返す"],"引数":{"params":"各 op の要求の辞書（形は各関数の説明を参照）"},"戻り値":"op ごとの結果の辞書（utility_relation_apply は output、utility_relation_discover は relations）","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"要求が辞書でない時は TypeError、項目の不足や値の誤りは ValueError（日本語）"}
import issue149_relation


# {"責務":"要求が辞書かを検査する","処理":["params が dict かを確かめる"],"引数":{"params":"要求の辞書"},"戻り値":"なし","副作用":"なし","エラー":"dict でない時は TypeError"}
def _need_dict(params):
    if not isinstance(params, dict):
        raise TypeError("要求は辞書で指定してください")


# {"責務":"要求の辞書から必要な項目を取り出し、無ければ ValueError にする","処理":["項目の有無を確かめる","無ければ日本語で項目名を示して止める","値をそのまま返す"],"引数":{"params":"要求の辞書","key":"取り出す項目の名前"},"戻り値":"項目の値","副作用":"なし","エラー":"項目が無い時は ValueError"}
def _need_key(params, key):
    # 項目の有無だけを見て、値の形は各関数で検査する
    if key not in params:
        raise ValueError(f"要求に {key} がありません")
    return params[key]


# {"責務":"行列とベクトルの積を求める op を実行する","処理":["要求が辞書か確かめる","vec と matrix を取り出す","relation_apply に渡し、output として返す"],"引数":{"params":"{\"vec\": 数の列, \"matrix\": 行の列}"},"戻り値":"{\"output\": 積のベクトル}","副作用":"なし","エラー":"要求が辞書でない時は TypeError、項目の不足や形の誤りは ValueError"}
def run_relation_apply(params):
    _need_dict(params)
    vec = _need_key(params, "vec")
    matrix = _need_key(params, "matrix")
    return {"output": issue149_relation.relation_apply(vec, matrix)}


# {"責務":"(入力, 出力) の組から関係を推定する op を実行する","処理":["要求が辞書か確かめる","pairs を取り出す","各組が二要素の列かを確かめ、discover_relations に渡す","relations として返す"],"引数":{"params":"{\"pairs\": [[a_vec, b_vec], ...]}"},"戻り値":"{\"relations\": [{\"offset\": ..., \"mean_error\": ...}]}","副作用":"なし","エラー":"要求が辞書でない時は TypeError、項目の不足や値の誤りは ValueError"}
def run_relation_discover(params):
    _need_dict(params)
    pairs = _need_key(params, "pairs")
    if not isinstance(pairs, (list, tuple)):
        raise ValueError("pairs は組の列で指定してください")
    # 組は [a_vec, b_vec] の形で受け取り、tuple に直して渡す
    normalized = []
    for index, pair in enumerate(pairs):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError(f"pairs の {index} 番目は [a_vec, b_vec] の形で指定してください")
        normalized.append((pair[0], pair[1]))
    return {"relations": issue149_relation.discover_relations(normalized)}


# 操作名から実行関数への対応。学習の入口はこの辞書だけを参照する。
OPS = {
    "utility_relation_apply": run_relation_apply,
    "utility_relation_discover": run_relation_discover,
}
