package project

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"time"
)

// タスクと保存の形式名・版（docs/stage-run-v1-draft.md）。
const (
	TaskFormat        = "open-llm-learner.task"
	TaskFormatVersion = "1"
	SaveFormat        = "open-llm-learner.save"
	SaveFormatVersion = "1"
	tasksDir          = "tasks"
	savesDir          = "saves"
	historyDir        = "history"
)

// 段階の状態。Flow の実行状態と語をそろえ、未実行は pending とする。
const (
	StagePending   = "pending"
	StageSucceeded = "succeeded"
	StageFailed    = "failed"
)

// 履歴の名前の後ろ（時刻と番号の部分）の形。ArchiveSave が作る名前に合わせる。
var historyNamePattern = regexp.MustCompile(`^[0-9]{8}-[0-9]{6}\.[0-9]{3}(-[0-9]+)?\.json$`)

// タスクの識別子に使える文字（ファイル名と保存名になるため、記号は限る）。
var validTaskID = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9._-]*$`)

// {"責務":{"Stage":"タスクの1段階（段階の id と、実行する入口の名前）を表す"},
//
//	"フィールド":{"ID":"タスク内で一意な段階の名前","Entry":"project.json の entrypoints にある入口の名前"}}
type Stage struct {
	ID    string   `json:"id"`
	Entry string   `json:"entry"`
	Retry int      `json:"retry,omitempty"`
	Use   []string `json:"use,omitempty"`
}

// MaxStageRetry は、段階の再試行回数（失敗後に追加で実行する回数）の上限。
const MaxStageRetry = 5

// {"責務":{"Task":"タスク定義（tasks/<id>.task.json）を表す"},
//
//	"フィールド":{"Format":"形式名","FormatVersion":"版（文字列）","ID":"タスクの識別子","Name":"表示名",
//	  "Stages":"段階の並び（宣言の順に実行する）"}}
type Task struct {
	Format        string  `json:"format"`
	FormatVersion string  `json:"format_version"`
	ID            string  `json:"id"`
	Name          string  `json:"name,omitempty"`
	Stages        []Stage `json:"stages"`
}

// {"責務":{"StageState":"保存に書く、段階1件の状態を表す"},
//
//	"フィールド":{"ID":"段階の名前","Entry":"入口の名前","Status":"pending・succeeded・failed",
//	  "RunID":"この段階の実行記録の識別子（実行した時）","Output":"段階の出力（成功した時）",
//	  "Error":"失敗の内容","StartedAt・FinishedAt":"開始と終了（UTC）"}}
type StageState struct {
	ID         string         `json:"id"`
	Entry      string         `json:"entry"`
	Status     string         `json:"status"`
	Attempts   int            `json:"attempts,omitempty"`
	Use        []string       `json:"use,omitempty"`
	RunID      string         `json:"run_id,omitempty"`
	Output     map[string]any `json:"output,omitempty"`
	Error      string         `json:"error,omitempty"`
	StartedAt  time.Time      `json:"started_at,omitempty"`
	FinishedAt time.Time      `json:"finished_at,omitempty"`
}

// {"責務":{"Save":"タスクの進み具合（段階ごとの状態と、最初の入力）を表す"},
//
//	"フィールド":{"Format":"形式名","FormatVersion":"版（文字列）","Task":"タスクの識別子",
//	  "Input":"タスクの最初の入力（再開の時も同じものを使う）","UpdatedAt":"最後に書いた時刻（UTC）",
//	  "Stages":"段階の状態（タスクの宣言の順）"}}
type Save struct {
	Format        string         `json:"format"`
	FormatVersion string         `json:"format_version"`
	Task          string         `json:"task"`
	Input         map[string]any `json:"input"`
	UpdatedAt     time.Time      `json:"updated_at"`
	Stages        []StageState   `json:"stages"`
}

// {"責務":{"ValidTaskID":"タスクの識別子として使えるかを確かめる"},
//
//	"引数":{"id":"識別子"},"戻り値":{"ok":"使えるならtrue"}}
func ValidTaskID(id string) bool {
	return validTaskID.MatchString(id)
}

// {"責務":{"LoadTask":"タスク定義を読み、形式と段階の内容を検査する"},
//
//	"処理":["識別子の形を確かめる","tasks/<id>.task.json を読む","形式名・版・段階（空でない・id が一意・入口がある）を検査する"],
//	"引数":{"id":"タスクの識別子"},"戻り値":{"t":"タスク定義"},
//	"エラー":{"ErrInvalid":"形式・段階の誤り","error":"読めない・識別子の形が違う"}}
func (p *Project) LoadTask(id string) (Task, error) {
	if !ValidTaskID(id) {
		return Task{}, fmt.Errorf("%w: タスクの識別子 %q は使えません", ErrInvalid, id)
	}
	data, err := os.ReadFile(filepath.Join(p.Dir, tasksDir, id+".task.json"))
	if err != nil {
		return Task{}, err
	}
	var t Task
	if err := json.Unmarshal(data, &t); err != nil {
		return Task{}, fmt.Errorf("%w: タスクをJSONとして読めません: %v", ErrInvalid, err)
	}
	if err := p.checkTask(t, id); err != nil {
		return Task{}, err
	}
	return t, nil
}

// {"責務":{"checkTask":"タスク定義の形式・版・段階を検査する"},
//
//	"処理":["形式名と版を確かめる","識別子が一致するか確かめる","段階が1つ以上あり、id が一意で、入口が存在することを確かめる"],
//	"引数":{"t":"タスク定義","id":"ファイル名から決まる識別子"},"エラー":{"ErrInvalid":"どれかに違反"}}
func (p *Project) checkTask(t Task, id string) error {
	if t.Format != TaskFormat || t.FormatVersion != TaskFormatVersion {
		return fmt.Errorf("%w: タスクの形式が違います（%s v%s）", ErrInvalid, t.Format, t.FormatVersion)
	}
	if t.ID != id {
		return fmt.Errorf("%w: タスクの id %q がファイル名 %q と違います", ErrInvalid, t.ID, id)
	}
	if len(t.Stages) == 0 {
		return fmt.Errorf("%w: タスク %q に段階がありません", ErrInvalid, id)
	}
	seen := map[string]bool{}
	for _, s := range t.Stages {
		if s.ID == "" || seen[s.ID] {
			return fmt.Errorf("%w: 段階の id %q が空か重複しています", ErrInvalid, s.ID)
		}
		seen[s.ID] = true
		for _, u := range s.Use {
			if !seen[u] || u == s.ID {
				return fmt.Errorf("%w: 段階 %q の use %q は、その前の段階を指していません", ErrInvalid, s.ID, u)
			}
		}
		if s.Retry < 0 || s.Retry > MaxStageRetry {
			return fmt.Errorf("%w: 段階 %q の再試行は 0〜%d の範囲で指定してください", ErrInvalid, s.ID, MaxStageRetry)
		}
		if _, ok := p.Entrypoints[s.Entry]; !ok {
			return fmt.Errorf("%w: 段階 %q の入口 %q がありません", ErrInvalid, s.ID, s.Entry)
		}
	}
	return nil
}

// {"責務":{"LoadSave":"タスクの保存を読む（無ければ ok=false）"},
//
//	"引数":{"id":"タスクの識別子"},"戻り値":{"s":"保存","ok":"保存があるか"},
//	"エラー":{"error":"読めない・形式が違う"}}
func (p *Project) LoadSave(id string) (Save, bool, error) {
	data, err := os.ReadFile(p.savePath(id))
	if os.IsNotExist(err) {
		return Save{}, false, nil
	}
	if err != nil {
		return Save{}, false, err
	}
	var s Save
	if err := json.Unmarshal(data, &s); err != nil {
		return Save{}, false, fmt.Errorf("%w: 保存をJSONとして読めません: %v", ErrInvalid, err)
	}
	if s.Format != SaveFormat || s.FormatVersion != SaveFormatVersion || s.Task != id {
		return Save{}, false, fmt.Errorf("%w: 保存の形式かタスクが違います", ErrInvalid)
	}
	return s, true, nil
}

// {"責務":{"WriteSave":"保存を一時ファイル経由で書き換える（途中で壊れないように）"},
//
//	"処理":["形式名と版、更新時刻を入れる","一時ファイルに書く","名前を変えて置き換える"],
//	"引数":{"s":"保存（Format・FormatVersion・UpdatedAt は上書きされる）"},
//	"エラー":{"error":"書けない"},"副作用":"saves/<タスク>.json を作り直す"}
func (p *Project) WriteSave(s Save) error {
	s.Format = SaveFormat
	s.FormatVersion = SaveFormatVersion
	s.UpdatedAt = time.Now().UTC()
	if err := os.MkdirAll(filepath.Join(p.Dir, savesDir), 0o755); err != nil {
		return err
	}
	data, err := json.MarshalIndent(s, "", "  ")
	if err != nil {
		return err
	}
	data = append(data, '\n')
	path := p.savePath(s.Task)
	tmp := path + ".tmp"
	if err := os.WriteFile(tmp, data, 0o644); err != nil {
		return err
	}
	return os.Rename(tmp, path)
}

// {"責務":{"savePath":"タスクの保存ファイルの場所を返す"},"引数":{"id":"タスクの識別子"},"戻り値":{"path":"保存ファイルのパス"}}
func (p *Project) savePath(id string) string {
	return filepath.Join(p.Dir, savesDir, id+".json")
}

// {"責務":{"NewSave":"タスク定義から、全段階 pending の保存を作る"},
//
//	"引数":{"t":"タスク定義","input":"タスクの最初の入力"},"戻り値":{"s":"保存"}}
func NewSave(t Task, input map[string]any) Save {
	s := Save{Task: t.ID, Input: input}
	for _, st := range t.Stages {
		s.Stages = append(s.Stages, StageState{ID: st.ID, Entry: st.Entry, Use: st.Use, Status: StagePending})
	}
	return s
}

// {"責務":{"ListTasks":"タスクの定義（tasks/<id>.task.json）の識別子を並べる"},
//
//	"処理":["tasks/ の .task.json を拾う（フォルダは無視）","識別子の名前順に並べる"],
//	"戻り値":{"ids":"識別子（名前順。フォルダが無ければ空）"},"エラー":{"error":"フォルダを読めない"}}
func (p *Project) ListTasks() ([]string, error) {
	entries, err := os.ReadDir(filepath.Join(p.Dir, tasksDir))
	if os.IsNotExist(err) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	const suffix = ".task.json"
	var ids []string
	for _, e := range entries {
		name := e.Name()
		if e.IsDir() || len(name) <= len(suffix) || name[len(name)-len(suffix):] != suffix {
			continue
		}
		ids = append(ids, name[:len(name)-len(suffix)])
	}
	sort.Strings(ids)
	return ids, nil
}

// {"責務":{"ListSaves":"保存のあるタスクの識別子を並べる"},"戻り値":{"ids":"識別子（名前順）"},"エラー":{"error":"フォルダを読めない"}}
func (p *Project) ListSaves() ([]string, error) {
	entries, err := os.ReadDir(filepath.Join(p.Dir, savesDir))
	if os.IsNotExist(err) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	var ids []string
	for _, e := range entries {
		if e.IsDir() || filepath.Ext(e.Name()) != ".json" {
			continue
		}
		ids = append(ids, e.Name()[:len(e.Name())-len(".json")])
	}
	sort.Strings(ids)
	return ids, nil
}

// {"責務":{"ArchiveSave":"タスクの保存を saves/history/ へ移す（前の保存を残し、再度の実行は新しい保存から始まる）"},
//
//	"処理":["識別子の形を確かめる","保存が無ければ何もしない","saves/history/<id>-<時刻>.json へ移す（同じ名前があれば番号を足す）"],
//	"引数":{"id":"タスクの識別子"},"戻り値":{"dst":"移した先のパス（無ければ空）","existed":"移す前に保存があったか"},
//	"エラー":{"ErrInvalid":"識別子の形が違う","error":"移せない"},"副作用":"saves/ の保存を履歴へ移す"}
func (p *Project) ArchiveSave(id string) (string, bool, error) {
	if !ValidTaskID(id) {
		return "", false, fmt.Errorf("%w: タスクの識別子 %q は使えません", ErrInvalid, id)
	}
	src := p.savePath(id)
	if _, err := os.Stat(src); errors.Is(err, os.ErrNotExist) {
		return "", false, nil
	} else if err != nil {
		return "", false, err
	}
	dir := filepath.Join(p.Dir, savesDir, historyDir)
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return "", false, err
	}
	// 同じ時刻に移した保存と名前が重ならないよう、番号を足しながら空きを探す。
	stamp := time.Now().UTC().Format("20060102-150405.000")
	for n := 1; ; n++ {
		name := fmt.Sprintf("%s-%s.json", id, stamp)
		if n > 1 {
			name = fmt.Sprintf("%s-%s-%d.json", id, stamp, n)
		}
		dst := filepath.Join(dir, name)
		_, err := os.Stat(dst)
		if errors.Is(err, os.ErrNotExist) {
			if err := os.Rename(src, dst); err != nil {
				return "", false, err
			}
			return dst, true, nil
		}
		if err != nil {
			return "", false, err
		}
	}
}

// {"責務":{"ListSaveHistory":"タスクの前の保存（saves/history/）の名前を、新しい順に並べる"},
//
//	"処理":["saves/history/ の <id>-<時刻>.json を拾う（別のタスクの名前は除く）","新しい順（名前の時刻の降順）に並べる"],
//	"引数":{"id":"タスクの識別子"},"戻り値":{"names":"履歴のファイル名（新しい順。無ければ空）"},
//	"エラー":{"ErrInvalid":"識別子の形が違う","error":"フォルダを読めない"}}
func (p *Project) ListSaveHistory(id string) ([]string, error) {
	if !ValidTaskID(id) {
		return nil, fmt.Errorf("%w: タスクの識別子 %q は使えません", ErrInvalid, id)
	}
	entries, err := os.ReadDir(filepath.Join(p.Dir, savesDir, historyDir))
	if os.IsNotExist(err) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	prefix := id + "-"
	var names []string
	for _, e := range entries {
		name := e.Name()
		if e.IsDir() || !strings.HasPrefix(name, prefix) {
			continue
		}
		// 後ろが「時刻（と番号）.json」の形の時だけ、このタスクの履歴とみなす（別のタスク名との混同を防ぐ）。
		if !historyNamePattern.MatchString(name[len(prefix):]) {
			continue
		}
		names = append(names, name)
	}
	sort.Sort(sort.Reverse(sort.StringSlice(names)))
	return names, nil
}

// {"責務":{"DeleteSave":"タスクの保存を消す（再度の実行は新しい保存から始まる）"},
//
//	"処理":["識別子の形を確かめる","saves/<id>.json を消す（無ければ何もしない）"],
//	"引数":{"id":"タスクの識別子"},"戻り値":{"existed":"消す前に保存があったか"},
//	"エラー":{"ErrInvalid":"識別子の形が違う","error":"消せない"},"副作用":"saves/ のファイルを1つ消す（実行記録 runs/ は消さない）"}
func (p *Project) DeleteSave(id string) (bool, error) {
	if !ValidTaskID(id) {
		return false, fmt.Errorf("%w: タスクの識別子 %q は使えません", ErrInvalid, id)
	}
	err := os.Remove(p.savePath(id))
	if errors.Is(err, os.ErrNotExist) {
		return false, nil
	}
	if err != nil {
		return false, err
	}
	return true, nil
}
