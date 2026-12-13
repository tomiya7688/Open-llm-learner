package cli

import (
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// 一時停止と再開の能力名。official.train の mod.json の provides と一致させる。
const (
	CapabilityPause  = "model.language.pause"
	CapabilityResume = "model.language.resume"
)

// 一時停止と再開の制限時間の既定。印を立てる・外すだけの操作なので短くてよい。
const defaultControlTimeout = time.Minute

// {"責務":{"ControlOptions":"oll pause・oll resume の指定を表す"},
//
//	"フィールド":{"Capability":"呼ぶ能力名（pause または resume）","ProjectDir":"Projectのフォルダ",
//	  "PauseFile":"印のパス（空なら既定の印）","UserMods":"利用者のMOD置き場（空可）","OfficialMods":"公式MODの場所（空可）",
//	  "Timeout":"呼出しの制限時間"}}
type ControlOptions struct {
	Capability   string
	ProjectDir   string
	PauseFile    string
	UserMods     string
	OfficialMods string
	Timeout      time.Duration
}

// {"責務":{"ControlCapability":"副命令の名前（pause・resume）を能力名へ対応づける"},
//
//	"処理":["pause なら一時停止の能力、resume なら再開の能力を返す","それ以外は空文字と false を返す"],
//	"引数":{"name":"副命令の名前"},
//	"戻り値":{"capability":"能力名（対応が無ければ空）","ok":"対応があるか"}}
func ControlCapability(name string) (string, bool) {
	switch name {
	case "pause":
		return CapabilityPause, true
	case "resume":
		return CapabilityResume, true
	}
	return "", false
}

// {"責務":{"ParseControlArgs":"oll pause・oll resume の引数を読み、指定を作る（task run と同じ作り）"},
//
//	"処理":["名前から能力を決める（対応が無ければ誤り）","フラグを読む（--pause-file・--user-mods・--official-mods・--timeout）",
//	  "位置引数は Project のフォルダ1つ","制限時間が 0 以下なら誤り"],
//	"引数":{"name":"副命令の名前","args":"副命令の後ろの引数","stderr":"使い方の表示先"},
//	"戻り値":{"opts":"指定","err":"引数の誤り"}}
func ParseControlArgs(name string, args []string, stderr io.Writer) (ControlOptions, error) {
	capability, ok := ControlCapability(name)
	if !ok {
		return ControlOptions{}, fmt.Errorf("未知の副命令です: %s", name)
	}
	fs := flag.NewFlagSet(name, flag.ContinueOnError)
	fs.SetOutput(stderr)
	pauseFile := fs.String("pause-file", "", "印のパス（省略時は既定の印）")
	userMods := fs.String("user-mods", "", "利用者のMOD置き場")
	officialMods := fs.String("official-mods", "", "公式MODの場所")
	timeout := fs.Duration("timeout", defaultControlTimeout, "呼出しの制限時間")
	if err := fs.Parse(args); err != nil {
		return ControlOptions{}, err
	}
	if fs.NArg() != 1 {
		return ControlOptions{}, fmt.Errorf("Projectのフォルダを1つ指定してください（例: oll %s ./myproject）", name)
	}
	if *timeout <= 0 {
		return ControlOptions{}, fmt.Errorf("--timeout は 0 より大きくしてください")
	}
	return ControlOptions{Capability: capability, ProjectDir: fs.Arg(0), PauseFile: *pauseFile,
		UserMods: *userMods, OfficialMods: *officialMods, Timeout: *timeout}, nil
}

// {"責務":{"controlInput":"一時停止・再開の要求の JSON を作る（trainer は空でない辞書を要求するため、印の指定が無くても鍵を1つ入れる）"},
//
//	"処理":["印のパスが空でなければ pause_file を入れる","空なら source に oll を入れ、既定の印を使わせる"],
//	"引数":{"pauseFile":"印のパス（空可）"},
//	"戻り値":{"input":"要求のJSON","err":"JSON の作成の失敗"}}
func controlInput(pauseFile string) (json.RawMessage, error) {
	if pauseFile != "" {
		return json.Marshal(map[string]string{"pause_file": pauseFile})
	}
	return json.Marshal(map[string]string{"source": "oll"})
}

// {"責務":{"RunControl":"一時停止または再開の能力を、official.train の MOD を通して呼び、結果を表示する"},
//
//	"処理":["Projectを開きMODを準備する","要求の JSON を作る","能力を制限時間付きで呼ぶ","結果の JSON を表示する"],
//	"引数":{"opts":"指定","stdout":"結果の出力先"},
//	"副作用":"MODのプロセスを起動する（終了時に Shutdown する）。印のファイルを作る・消す（MOD側）",
//	"エラー":{"error":"Projectを開けない・MODが無い・能力や動作が拒否された・印を操作できない"}}
func RunControl(opts ControlOptions, stdout io.Writer) error {
	_, h, err := openHost(opts.ProjectDir, opts.UserMods, opts.OfficialMods)
	if err != nil {
		return err
	}
	defer h.Shutdown()
	input, err := controlInput(opts.PauseFile)
	if err != nil {
		return err
	}
	ctx, cancel := context.WithTimeout(context.Background(), opts.Timeout)
	defer cancel()
	out, err := h.Invoke(ctx, "", protocol.Target{Capability: opts.Capability}, input)
	if err != nil {
		return err
	}
	_, err = fmt.Fprintln(stdout, string(out))
	return err
}
