package cli

import (
	"strings"
	"testing"

	"github.com/tomiya7688/open-llm-learner/core/internal/bench"
)

// {"責務":{"TestModWarningOnlyWhenRecordedAndDifferent":"MODの注意は、両方に記録があって違う時だけ出すことを確かめる"},
//
//	"引数":{"t":"テストの状態"}}
func TestModWarningOnlyWhenRecordedAndDifferent(t *testing.T) {
	a := bench.Report{Mod: "official.llm"}
	if ModWarning(a, bench.Report{Mod: "official.llm"}) != "" {
		t.Fatal("同じMODで注意を出しています")
	}
	if ModWarning(a, bench.Report{}) != "" {
		t.Fatal("記録の無い結果で注意を出しています")
	}
	if w := ModWarning(a, bench.Report{Mod: "user.llm"}); !strings.Contains(w, "答えたMOD") {
		t.Fatalf("違うMODの注意がありません: %q", w)
	}
	if w := ModWarning(bench.Report{JudgeMod: "x"}, bench.Report{JudgeMod: "y"}); !strings.Contains(w, "判定のMOD") {
		t.Fatalf("判定MODの注意がありません: %q", w)
	}
}
