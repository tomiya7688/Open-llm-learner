#!/usr/bin/env python3
# 夜間コードレビューの既定の組（U946・S7・N7）。利用者が名前で選んだ時だけ、時間枠と資源の区分とエージェントの目標を要求に入れる。
# {"責務":{"module":"「夜間コードレビュー」の組を要求に展開する。組を選ばない時は何も入れない"},
#  "処理":["要求の preset を読み、無ければ何もしない","名前が未知なら拒否する","time_window は利用者の指定を優先し、無ければ 22:00〜07:00 を入れて trainer.window_options で検査する","resource_modes は利用者の指定を優先し、無ければ類型 G の既定（resources の仕組み）を入れる","goal は利用者の指定を優先し、無ければコードレビューの目標を入れる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"書かない","外部":"なし（hardware.detect は hw を渡さない時だけ呼ぶ）"}}
import resource_modes
import trainer

PRESET_NAME = "夜間コードレビュー"  # 組の名前。要求の preset にこの文字列を入れた時だけ展開する
PRESET_TYPE = "G"  # 資源の区分の類型。CPU 割合が低い（0.25）方の区分。設計書の類型 G（一般の人の夜間用）
DEFAULT_WINDOW = {"start": "22:00", "end": "07:00"}  # 既定の夜間の時間枠。既定では有効にせず、要求で指定した時だけ効く
AGENT_GOAL = "変更されたコードを読み、問題点（バグ・危険な書き方・規則違反）を指摘する。"  # エージェントの既定の目標（agent_run の goal）


# {"責務":{"NightReviewError":"組の名前・時間枠の誤りを表す例外（黙って補正せず拒否する）"}}
class NightReviewError(ValueError):
    pass


# {"責務":{"default_hardware":"資源の区分に使う機器の情報を、渡されなかった時だけ検知する"},
#  "処理":["hw が None なら hardware.detect で検知する","それ以外は渡された hw をそのまま返す"],
#  "引数":{"hw":"機器の情報（cores を読む）。None なら検知する"},"戻り値":{"hw":"機器の情報の辞書"}}
def default_hardware(hw):
    if hw is not None:
        return hw
    import hardware
    return hardware.detect()


# {"責務":{"check_window":"時間枠が train の time_window として正しいかを検査する"},
#  "処理":["trainer.window_options に time_window を渡し、checkpoint_every は 1 として形式だけ検査する","trainer.InputError は NightReviewError に言い換える"],
#  "引数":{"window":"時間枠の辞書（start・end・任意の weekdays）"},
#  "戻り値":{"window":"検査を通った時間枠（渡されたものをそのまま返す）"},
#  "エラー":{"NightReviewError":"時間枠の形式が誤り"}}
def check_window(window):
    try:
        trainer.window_options({"time_window": window}, {"checkpoint_every": 1})  # 形式の検査だけに使う
    except trainer.InputError as e:
        raise NightReviewError(str(e))
    return window


# {"責務":{"expand_preset":"要求の preset が「夜間コードレビュー」なら、時間枠・資源の区分・目標を要求に入れた新しい辞書を返す"},
#  "処理":["preset が無ければ、要求を複製して返す（何も入れない）","preset が未知の名前なら拒否する","preset は取り除き、time_window は利用者の値か DEFAULT_WINDOW にして check_window で検査する","resource_modes は利用者の値を優先し、無ければ defaults_from_profile（類型 G）の値を入れて validate_modes で検査する","goal は利用者の値を優先し、無ければ AGENT_GOAL を入れる"],
#  "引数":{"req":"利用者の要求（preset・time_window・resource_modes・goal を読む）","hw":"機器の情報（省略時は検知する）"},
#  "戻り値":{"out":"展開後の要求の辞書（元の辞書は変えない）"},
#  "エラー":{"NightReviewError":"preset の名前が未知、または時間枠の形式が誤り、または資源の区分の値が誤り"},
#  "補足":"time_window・resource_modes の検査は既存の関数（trainer.window_options・resource_modes.validate_modes）をそのまま使う"}
def expand_preset(req, hw=None):
    name = req.get("review_preset")
    if name is None:  # 組を選ばない時は何も入れない（既定の挙動のまま）
        return dict(req)
    if name != PRESET_NAME:
        raise NightReviewError(f"未知の組の名前です: {name!r}（使えるのは「{PRESET_NAME}」だけです）")
    out = {k: v for k, v in req.items() if k != "review_preset"}
    window = req.get("time_window")
    out["time_window"] = check_window(DEFAULT_WINDOW if window is None else window)
    if out.get("resource_modes") is None:
        base = resource_modes.defaults_from_profile(PRESET_TYPE, default_hardware(hw))
        out["resource_modes"] = base
    if not isinstance(out["resource_modes"], dict):
        raise NightReviewError("resource_modes は辞書で指定してください")
    try:
        resource_modes.validate_modes(out["resource_modes"])
    except resource_modes.ResourceModeError as e:
        raise NightReviewError(str(e))
    if out.get("goal") is None:
        out["goal"] = AGENT_GOAL
    return out


# {"責務":{"expand_agent_config":"エージェントの設定（config の辞書）に組の名前があれば、目標の既定を入れた新しい辞書を返す（U980）"},
#  "処理":["preset が無い（None）なら、設定をそのまま返す","preset が「夜間コードレビュー」以外なら拒否する","preset は取り除き、goal が無い時だけ AGENT_GOAL を入れる（既存の goal は上書きしない）"],
#  "引数":{"cfg":"エージェントの設定の辞書（goal・preset を読む）"},
#  "戻り値":{"out":"展開後の設定の辞書（preset が無い時は cfg そのもの）"},
#  "エラー":{"NightReviewError":"preset の名前が未知の時"},
#  "副作用":{"ファイル":"書かない","外部":"なし"}}
def expand_agent_config(cfg):
    # 組の名前が無い時は何も入れず、同じ辞書をそのまま返す（従来の挙動）
    if cfg.get("review_preset") is None:
        return cfg
    name = cfg.get("review_preset")
    if name != PRESET_NAME:
        raise NightReviewError(f"未知の組の名前です: {name!r}（使えるのは「{PRESET_NAME}」だけです）")
    out = {k: v for k, v in cfg.items() if k != "review_preset"}  # 元の辞書は変えない
    if out.get("goal") is None:  # 利用者の目標があれば優先する
        out["goal"] = AGENT_GOAL
    return out
