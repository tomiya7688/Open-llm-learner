# 学習済みモデルの層ごとの大きさを返す操作（layer_sizes_op）。model_dir 直下の通常ファイル 1 つを 1 層として、名前順に大きさ（バイト）を返す。読むだけで、ファイルは書き換えない
import os

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "layer_sizes_op"

# 受け付ける操作の辞書（trainer.OPS へ登録する）
OPS = {}

# 成果物の置き場の既定（docs の例 ./models）。要求に root が無い時に使う
DEFAULT_ROOT = "models"


# {"責務":{"_real_root":"成果物の置き場（root）を実パスにそろえる。無い・空・文字列でない時は既定の置き場を使う"},"処理":["root が無ければ既定の置き場にする","文字列・空・NUL を含む時は ValueError にする","実パスを返す"],"引数":{"root":"成果物の置き場（str または None）"},"戻り値":{"型":"str","内容":"実パス"},"副作用":{"対象":"なし"},"エラー":{"ValueError":"root が文字列でない・空・NUL を含む"}}
def _real_root(root):
    # 省略時は既定の置き場を使う（成果物の置き場を指定しない呼び出しのため）
    if root is None:
        root = DEFAULT_ROOT
    if not isinstance(root, str) or not root.strip() or "\0" in root:
        raise ValueError("root は空でない文字列（成果物の置き場のフォルダ）で指定してください")
    return os.path.realpath(root.strip())


# {"責務":{"_inside_root":"model_dir の実パスが root の中（root そのものを除く）にあるかを判定する"},"処理":["両方を実パスにそろえる","model_dir が root と同じ、または root の外なら偽にする","root の下なら真にする"],"引数":{"model_dir":"調べる実パス","root":"成果物の置き場の実パス"},"戻り値":{"型":"bool","内容":"root の下にあるか"},"副作用":{"対象":"なし"},"エラー":"なし"}
def _inside_root(model_dir, root):
    # 区切り文字を付けて比べ、/a/bc が /a/b の中と誤判定されないようにする
    return model_dir.startswith(root + os.sep)


# {"責務":{"_layers":"model_dir 直下の通常ファイルの名前と大きさを、名前順の一覧にする（リンクとフォルダは数えない）"},"処理":["名前順に直下を見る","リンクとフォルダを除き、通常ファイルの大きさを取る"],"引数":{"model_dir":"成果物のフォルダ（実パス）"},"戻り値":{"型":"list","内容":"[{name, bytes}] の一覧"},"副作用":{"対象":"model_dir 直下を読むだけ"},"エラー":"なし"}
def _layers(model_dir):
    layers = []
    for name in sorted(os.listdir(model_dir)):
        path = os.path.join(model_dir, name)
        # リンクとフォルダは層として数えない（リンク先を読まないため）
        if os.path.islink(path) or not os.path.isfile(path):
            continue
        layers.append({"name": name, "bytes": os.path.getsize(path)})
    return layers


# {"責務":{"run":"model_dir 直下の通常ファイルを層とみなし、名前と大きさの一覧を返す（op: layer_sizes_op）"},"処理":["params が dict でなければ TypeError にする","model_dir（空でない文字列）と root を確かめ、model_dir を実パスにする","model_dir が root の中にあり、フォルダとして実在することを確かめる","直下の通常ファイルを名前順に並べて大きさを返す"],"引数":{"params":"{model_dir: 文字列（root の中のフォルダ）, root: 文字列（任意。省略時は既定の置き場）}"},"戻り値":{"型":"dict","内容":"{layers: [{name: 文字列, bytes: 整数}]}"},"副作用":{"対象":"読むだけ"},"エラー":{"TypeError":"params が dict でない","ValueError":"model_dir が空・文字列でない、root の外、またはフォルダとして無い"}}
def run(params):
    # 規格の入口。dict 以外は受けない（呼び出し側の型の誤りを早く知らせるため）
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    model_dir = params.get("model_dir")
    if not isinstance(model_dir, str) or not model_dir.strip() or "\0" in model_dir:
        raise ValueError("model_dir は空でない文字列で指定してください")
    root = _real_root(params.get("root"))
    real = os.path.realpath(model_dir.strip())
    # 成果物の置き場の外は扱わない（リンクで抜ける場合も、実パスで判定する）
    if not _inside_root(real, root):
        raise ValueError("model_dir が成果物の置き場の外にあるため拒否します")
    if not os.path.isdir(real):
        raise ValueError("model_dir がフォルダとして見つかりません")
    return {"layers": _layers(real)}


OPS[OP_NAME] = run
