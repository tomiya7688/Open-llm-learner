"""利用者の目的と資源から、手法の候補を理由付きで推薦するモジュールです。

標準ライブラリのみを使う純粋な規則ベースの推薦です。学習済みの順位付けや
ベンチマークの結果は使いません。規則は RULES に手書きで固定しています。
"""

# 規則の一覧です。1件は目的・必要VRAM・手法名・理由を持つ辞書です。
# 同じ目的の中では、記述された順が並び替えの同順位の決め手になります。
RULES = [
    # {"purpose":"翻訳","needs_vram_mb":0,"method":"辞書・規則による変換","reason":"..."}
    {
        "purpose": "翻訳",
        "needs_vram_mb": 0,
        "method": "辞書・規則による変換",
        "reason": "対訳辞書と規則だけで動き、学習も GPU も不要です。語順の変化は苦手です。",
    },
    {
        "purpose": "翻訳",
        "needs_vram_mb": 2048,
        "method": "小型 Transformer 翻訳モデル",
        "reason": "文単位の翻訳を学習済みモデルで行います。小さな VRAM で動きます。",
    },
    {
        "purpose": "翻訳",
        "needs_vram_mb": 8192,
        "method": "大型 LLM による翻訳",
        "reason": "言い回しや文脈を広く扱えますが、VRAM を多く使います。",
    },
    {
        "purpose": "校正",
        "needs_vram_mb": 0,
        "method": "正規表現による規則校正",
        "reason": "表記ゆれや誤字の決まったパターンを、学習不要で確実に直せます。",
    },
    {
        "purpose": "校正",
        "needs_vram_mb": 0,
        "method": "n-gram 言語モデルによる校正",
        "reason": "前後の語のつながりから不自然な語を見つけます。学習データが必要です。",
    },
    {
        "purpose": "校正",
        "needs_vram_mb": 2048,
        "method": "小型 Transformer 校正モデル",
        "reason": "文脈を使った校正を行います。学習データと VRAM が必要です。",
    },
    {
        "purpose": "要約",
        "needs_vram_mb": 0,
        "method": "抽出型要約（文のスコア付け）",
        "reason": "原文の重要な文を選んで並べます。学習不要で、原文にない語は生成しません。",
    },
    {
        "purpose": "要約",
        "needs_vram_mb": 3072,
        "method": "小型 Transformer 要約モデル",
        "reason": "原文を言い換えて短くまとめます。小さな VRAM で動きます。",
    },
    {
        "purpose": "要約",
        "needs_vram_mb": 8192,
        "method": "大型 LLM による要約",
        "reason": "長い文書を自然な文にまとめられますが、VRAM を多く使います。",
    },
    {
        "purpose": "チャット",
        "needs_vram_mb": 0,
        "method": "規則ベースの応答",
        "reason": "決まった質問と答えの対応で応答します。学習不要で、想定外の質問には答えられません。",
    },
    {
        "purpose": "チャット",
        "needs_vram_mb": 512,
        "method": "検索に基づく応答（Retrieval）",
        "reason": "登録された資料から該当箇所を探して答えます。生成モデルは不要です。",
    },
    {
        "purpose": "チャット",
        "needs_vram_mb": 4096,
        "method": "小型 Decoder LLM による応答",
        "reason": "自由な会話を生成できますが、VRAM と学習が必要です。",
    },
    {
        "purpose": "検索",
        "needs_vram_mb": 0,
        "method": "BM25 による全文検索",
        "reason": "語の出現頻度で文書を並べます。学習不要で、言い換えには弱いです。",
    },
    {
        "purpose": "検索",
        "needs_vram_mb": 1024,
        "method": "埋め込みベクトルによる検索（Retrieval）",
        "reason": "意味の近い文書を見つけられます。埋め込みモデルの VRAM が必要です。",
    },
    {
        "purpose": "分類",
        "needs_vram_mb": 0,
        "method": "キーワード規則による分類",
        "reason": "決まった語の有無でラベルを付けます。学習不要で、説明しやすい方法です。",
    },
    {
        "purpose": "分類",
        "needs_vram_mb": 0,
        "method": "n-gram 特徴による分類器",
        "reason": "学習データから分類器を作ります。GPU は不要です。",
    },
    {
        "purpose": "分類",
        "needs_vram_mb": 2048,
        "method": "小型 Transformer 分類モデル",
        "reason": "文脈を使って精度の高い分類ができます。学習と VRAM が必要です。",
    },
]


# {"責務":"目的と資源の値を検査する","処理":["型と範囲を確認する","不正なら例外を送出する"],"引数":{"purpose":"目的の文字列","vram_mb":"利用できる VRAM（MB）","ram_mb":"利用できる RAM（MB）"},"戻り値":"なし","エラー":"型が不正なら TypeError、範囲外または未知の目的なら ValueError"}
def _validate_inputs(purpose, vram_mb, ram_mb):
    # 目的は文字列である必要がある
    if not isinstance(purpose, str):
        raise TypeError("目的は文字列で指定してください。")
    # 未知の目的は規則がないので推薦できない
    known = {rule["purpose"] for rule in RULES}
    if purpose not in known:
        raise ValueError("未対応の目的です: " + purpose)
    # 資源量は bool を除く整数のみ受け付ける（bool は int の派生型のため除外する）
    for name, value in (("vram_mb", vram_mb), ("ram_mb", ram_mb)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(name + " は整数で指定してください。")
        if value < 0:
            raise ValueError(name + " は 0 以上で指定してください。")


# {"責務":"目的と資源に合う手法候補を順位付きで返す","処理":["入力を検査する","目的に一致する規則を集める","収まる手法を先に、必要VRAMの少ない順に並べる"],"引数":{"purpose":"利用者が選んだ目的","vram_mb":"利用できる VRAM（MB）","ram_mb":"利用できる RAM（MB）"},"戻り値":"method・reason・fits を持つ辞書のリスト","エラー":"入力が不正なら TypeError または ValueError"}
def recommend(purpose, vram_mb, ram_mb):
    _validate_inputs(purpose, vram_mb, ram_mb)
    candidates = []
    # 目的に一致する規則だけを候補にする
    for rule in RULES:
        if rule["purpose"] != purpose:
            continue
        # 必要 VRAM が利用可能量以下で、RAM の値が有効なら収まると判定する
        fits = rule["needs_vram_mb"] <= vram_mb and ram_mb >= 0
        candidates.append(
            {
                "method": rule["method"],
                "reason": rule["reason"],
                "fits": fits,
                "_needs": rule["needs_vram_mb"],
            }
        )
    # 収まる手法を先頭にし、同じ組の中では必要 VRAM の少ない順にする（安定ソート）
    candidates.sort(key=lambda item: (not item["fits"], item["_needs"]))
    # 並べ替え用の内部キーは返り値から取り除く
    for item in candidates:
        del item["_needs"]
    return candidates
