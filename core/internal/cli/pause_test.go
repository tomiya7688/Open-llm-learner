package cli

import (
	"bytes"
	"testing"
	"time"
)

// {"責務":{"TestParseControlArgsTable":"oll pause・oll resume の引数解析を表形式で確かめる（能力名・フラグ・誤り）"},
//
//	"処理":["正しい指定の組合せを能力名と値へ対応づけて確かめる","誤りの指定は err になることを確かめる"],
//	"引数":{"t":"試験の枠"},"戻り値":"なし","副作用":{}}
func TestParseControlArgsTable(t *testing.T) {
	cases := []struct {
		name        string
		cmd         string
		args        []string
		wantCap     string
		wantDir     string
		wantFile    string
		wantTimeout time.Duration
		wantErr     bool
	}{
		{"pause の最小", "pause", []string{"./p"}, CapabilityPause, "./p", "", defaultControlTimeout, false},
		{"resume の最小", "resume", []string{"./p"}, CapabilityResume, "./p", "", defaultControlTimeout, false},
		{"印のパスを指定", "pause", []string{"--pause-file", "/x/pause.flag", "./p"}, CapabilityPause, "./p", "/x/pause.flag", defaultControlTimeout, false},
		{"制限時間を指定", "resume", []string{"--timeout", "5s", "./p"}, CapabilityResume, "./p", "", 5 * time.Second, false},
		{"フラグを位置引数の後ろに置くと誤り", "pause", []string{"./p", "--pause-file", "x"}, "", "", "", 0, true},
		{"Projectが無い", "pause", []string{}, "", "", "", 0, true},
		{"位置引数が多い", "resume", []string{"./a", "./b"}, "", "", "", 0, true},
		{"制限時間が0", "pause", []string{"--timeout", "0", "./p"}, "", "", "", 0, true},
		{"制限時間が負", "resume", []string{"--timeout", "-1s", "./p"}, "", "", "", 0, true},
		{"未知の副命令", "stop", []string{"./p"}, "", "", "", 0, true},
		{"未知のフラグ", "pause", []string{"--nope", "./p"}, "", "", "", 0, true},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			var stderr bytes.Buffer
			got, err := ParseControlArgs(c.cmd, c.args, &stderr)
			if c.wantErr {
				if err == nil {
					t.Fatalf("誤りになるはずが、成功した: %+v", got)
				}
				return
			}
			if err != nil {
				t.Fatalf("成功するはずが誤り: %v", err)
			}
			if got.Capability != c.wantCap {
				t.Errorf("能力名 = %q, want %q", got.Capability, c.wantCap)
			}
			if got.ProjectDir != c.wantDir {
				t.Errorf("Projectのフォルダ = %q, want %q", got.ProjectDir, c.wantDir)
			}
			if got.PauseFile != c.wantFile {
				t.Errorf("印のパス = %q, want %q", got.PauseFile, c.wantFile)
			}
			if got.Timeout != c.wantTimeout {
				t.Errorf("制限時間 = %v, want %v", got.Timeout, c.wantTimeout)
			}
		})
	}
}

// {"責務":{"TestControlCapabilityNames":"副命令の名前が能力名へ正しく対応し、未知の名前は対応が無いことを確かめる"},
//
//	"処理":["pause と resume の対応を確かめる","run・空・似た名前は対応が無いことを確かめる"],
//	"引数":{"t":"試験の枠"},"戻り値":"なし","副作用":{}}
func TestControlCapabilityNames(t *testing.T) {
	if c, ok := ControlCapability("pause"); !ok || c != "model.language.pause" {
		t.Errorf("pause = (%q, %v)", c, ok)
	}
	if c, ok := ControlCapability("resume"); !ok || c != "model.language.resume" {
		t.Errorf("resume = (%q, %v)", c, ok)
	}
	for _, name := range []string{"", "run", "pauses", "Pause"} {
		if _, ok := ControlCapability(name); ok {
			t.Errorf("%q に対応があってはならない", name)
		}
	}
}

// {"責務":{"TestControlInput":"要求の JSON が空でない辞書になり、印の指定が優先されることを確かめる"},
//
//	"処理":["印の指定がある時は pause_file を入れる","無い時は空でない辞書（source）になる"],
//	"引数":{"t":"試験の枠"},"戻り値":"なし","副作用":{}}
func TestControlInput(t *testing.T) {
	got, err := controlInput("/x/pause.flag")
	if err != nil || string(got) != `{"pause_file":"/x/pause.flag"}` {
		t.Errorf("印あり = %s, %v", got, err)
	}
	got, err = controlInput("")
	if err != nil || string(got) != `{"source":"oll"}` {
		t.Errorf("印なし = %s, %v", got, err)
	}
}
