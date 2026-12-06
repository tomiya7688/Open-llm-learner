package project

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/event"
	"github.com/tomiya7688/open-llm-learner/core/internal/flow"
)

// 実行記録の形式名と版（docs/project-format-v1.md の「実行記録」を参照）。
const (
	RunFormat        = "open-llm-learner.run"
	RunFormatVersion = 1
	runsDir          = "runs"
)

// 実行記録の種類。古い記録は種類を持たないので、空の時は flow として扱う。
const (
	KindFlow  = "flow"  // oll run による Flow の実行
	KindBench = "bench" // oll bench によるベンチマークの実行
)

// 実行記録のファイル名に使えない文字を置き換える。
var unsafeRunName = regexp.MustCompile(`[^A-Za-z0-9._-]`)

// {"責務":{"RunRecord":"1回のFlow実行の記録（Task Stateの土台）を表す"},
//
//	"処理":["実行の識別子・入口・状態・時刻を持つ","ノードごとの状態と、endの出力を持つ"],
//	"フィールド":{"Format":"形式名","Kind":"種類（flow・bench。空は flow）","FormatVersion":"版","ID":"実行の識別子（ファイル名になる）",
//	  "Entry":"入口の名前（benchでは定義のid）","Status":"succeeded・failed・timed_out・cancelled のいずれか",
//	  "Error":"失敗の内容（成功時は空）","StartedAt":"開始時刻（UTC）","FinishedAt":"終了時刻（UTC）",
//	  "Nodes":"ノードidごとの状態","NodeTimes":"実行したノードの開始・終了時刻","NodeErrors":"失敗したノードのエラー内容",
//	  "NodeEvents":"modノードが送ったイベント（届いた順）","EventsDropped":"上限を超えて捨てたイベントの件数",
//	  "Output":"endの出力"},
//	"補足":"Statusの語は Flow の実行状態（flow.Status*）と揃えてある"}
type RunRecord struct {
	Format        string                   `json:"format"`
	Kind          string                   `json:"kind,omitempty"`
	Task          string                   `json:"task,omitempty"`
	Stage         string                   `json:"stage,omitempty"`
	FormatVersion int                      `json:"format_version"`
	ID            string                   `json:"id"`
	Entry         string                   `json:"entry"`
	Status        string                   `json:"status"`
	Error         string                   `json:"error,omitempty"`
	StartedAt     time.Time                `json:"started_at"`
	FinishedAt    time.Time                `json:"finished_at"`
	Nodes         map[string]string        `json:"nodes,omitempty"`
	NodeTimes     map[string]flow.Timing   `json:"node_times,omitempty"`
	NodeErrors    map[string]string        `json:"node_errors,omitempty"`
	NodeEvents    map[string][]event.Event `json:"node_events,omitempty"`
	EventsDropped map[string]int           `json:"events_dropped,omitempty"`
	Output        map[string]any           `json:"output,omitempty"`
}

// {"責務":{"SaveRun":"実行記録を runs/ の新しいファイルへ書く（既存は上書きしない）"},
//
//	"処理":["記録の形式名・版を入れ、識別子が無ければ開始時刻から作る","runs/ を作る",
//	  "<識別子>.json を排他的に作って書く（作った識別子は同じ名前なら -2・-3 と番号を付け直す。明示した識別子は同じ名前なら失敗する）"],
//	"引数":{"p":"Project","rec":"実行記録（Format・FormatVersion は上書きされる）"},
//	"戻り値":{"path":"書いたファイルのパス"},"エラー":{"error":"作れない・既に同名がある・書けない"},
//	"副作用":"runs/ にファイルを1つ作る"}
func SaveRun(p *Project, rec RunRecord) (string, error) {
	rec.Format = RunFormat
	rec.FormatVersion = RunFormatVersion
	generated := rec.ID == ""
	if generated {
		rec.ID = rec.StartedAt.UTC().Format("20060102-150405.000")
	}
	base := unsafeRunName.ReplaceAllString(rec.ID, "_")
	dir := filepath.Join(p.Dir, runsDir)
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return "", err
	}
	// 識別子を作った時刻はミリ秒単位なので、同じ時刻の記録が続くと同じ名前になる。
	// 作った識別子（時刻から作る時だけ）は -2・-3 と番号を付けて避ける。明示した識別子は上書きしない。
	for n := 1; ; n++ {
		rec.ID = base
		if generated && n > 1 {
			rec.ID = fmt.Sprintf("%s-%d", base, n)
		}
		data, err := json.MarshalIndent(rec, "", "  ")
		if err != nil {
			return "", err
		}
		data = append(data, '\n')
		path := filepath.Join(dir, rec.ID+".json")
		f, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)
		if err != nil {
			if generated && os.IsExist(err) && n < 1000 {
				continue
			}
			return "", fmt.Errorf("実行記録を作れません: %w", err)
		}
		if _, err := f.Write(data); err != nil {
			f.Close()
			return "", err
		}
		if err := f.Close(); err != nil {
			return "", err
		}
		return path, nil
	}
}

// {"責務":{"ListRuns":"runs/ にある実行記録を、識別子の順（古い順）に読む"},
//
//	"処理":["runs/ の .json を名前順に並べる（runs/ が無ければ空）","各ファイルを実行記録として読み、形式名を確かめる"],
//	"引数":{"p":"Project"},"戻り値":{"recs":"実行記録の一覧"},
//	"エラー":{"error":"読めない・形式が違う記録がある（どの記録かを含む）"}}
func ListRuns(p *Project) ([]RunRecord, error) {
	dir := filepath.Join(p.Dir, runsDir)
	entries, err := os.ReadDir(dir)
	if os.IsNotExist(err) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	var recs []RunRecord
	for _, e := range entries {
		if e.IsDir() || filepath.Ext(e.Name()) != ".json" {
			continue
		}
		rec, err := readRun(filepath.Join(dir, e.Name()))
		if err != nil {
			return nil, err
		}
		recs = append(recs, rec)
	}
	sort.Slice(recs, func(i, j int) bool { return recs[i].ID < recs[j].ID })
	return recs, nil
}

// {"責務":{"LoadRun":"識別子で1件の実行記録を読む"},
//
//	"引数":{"p":"Project","id":"実行の識別子"},"戻り値":{"rec":"実行記録"},
//	"エラー":{"error":"無い・読めない・形式が違う"}}
func LoadRun(p *Project, id string) (RunRecord, error) {
	return readRun(filepath.Join(p.Dir, runsDir, unsafeRunName.ReplaceAllString(id, "_")+".json"))
}

// {"責務":{"readRun":"実行記録のファイルを読み、形式名と版を確かめる"},
//
//	"引数":{"path":"実行記録のファイル"},"戻り値":{"rec":"実行記録"},
//	"エラー":{"error":"読めない、JSONでない、形式名か版が違う"}}
func readRun(path string) (RunRecord, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return RunRecord{}, err
	}
	var rec RunRecord
	if err := json.Unmarshal(data, &rec); err != nil {
		return RunRecord{}, fmt.Errorf("実行記録 %s を読めません: %w", filepath.Base(path), err)
	}
	if rec.Format != RunFormat || rec.FormatVersion != RunFormatVersion {
		return RunRecord{}, fmt.Errorf("実行記録 %s の形式が違います（%s v%d）", filepath.Base(path), rec.Format, rec.FormatVersion)
	}
	return rec, nil
}
