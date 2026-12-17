# Neo の設定の辞書を、キー順の「キー: 値」の文字列の一覧にする純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: キーは str に限る。空（空白のみを含む）のキーは ValueError にする
# 判断: キーの日本語ラベルは持たず、キーをそのまま出す。並びはキーの文字列順（昇順）とする
# 判断: 値は str() で文字列化する（None は "None"、bool は "True" のように出す）


# {"責務":{"config_lines":"設定の辞書を、キーの文字列順に「キー: 値」の行の list にする"},
#  "処理":["config が dict か確かめ、違えば TypeError にする","各キーが str か確かめ、違えば TypeError にする","キーが空白のみなら ValueError にする","キーを文字列順に並べる","「キー: str(値)」の行を作って list にして返す"],
#  "引数":{"config":"設定の辞書（キーは str）"},
#  "戻り値":{"lines":"「キー: 値」の行の list。辞書が空なら []"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"config が dict でない、またはキーが str でない時","ValueError":"キーが空白のみの時"},
#  "補足":["値の型は問わず、str() で文字列にする"]}
def config_lines(config: dict) -> list:
    # 設定は dict でなければならない
    if not isinstance(config, dict):
        raise TypeError("config は dict で指定してください")

    # キーの型と中身を先に確かめる
    keys = list(config.keys())
    for key in keys:
        if not isinstance(key, str):
            raise TypeError("キーは文字列で指定してください: " + repr(key))
        if key.strip() == "":
            raise ValueError("空のキーは使えません")

    # キーの文字列順に行を作る
    lines = []
    for key in sorted(keys):
        lines.append(key + ": " + str(config[key]))
    return lines
