package main

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestRemediationExampleReplacesPriorPeriod(t *testing.T) {
	dir := filepath.Join("..", "..", "examples", "remediation")
	template := filepath.Join(dir, "template.json")
	out := t.TempDir()
	var models [2]string
	var rendered [2]string
	for i, period := range []string{"a", "b"} {
		payload := filepath.Join(dir, "period-"+period+".json")
		code, model, errs := do("bind", template, payload)
		if code != 0 || model == "" || errs != "" {
			t.Fatalf("%s bind: %d %s", period, code, errs)
		}
		if code, repeated, errs := do("bind", template, payload); code != 0 || repeated != model || errs != "" {
			t.Fatalf("%s repeat bind differed: %d %s", period, code, errs)
		}
		models[i] = filepath.Join(out, period+".json")
		rendered[i] = filepath.Join(out, period)
		if err := os.WriteFile(models[i], []byte(model), 0600); err != nil {
			t.Fatal(err)
		}
		for _, cmd := range []string{"generate", "check"} {
			if code, _, errs := do(cmd, models[i], rendered[i]); code != 0 {
				t.Fatalf("%s %s: %d %s", period, cmd, code, errs)
			}
		}
		html, err := os.ReadFile(filepath.Join(rendered[i], "dashboard.html"))
		if err != nil {
			t.Fatal(err)
		}
		must := [][]string{
			{"2026-11-22", "<td>Documentation</td>", "Overdue items</p>\n<p class=\"stat-value\">Unknown</p>"},
			{"2026-11-29", "<td>Service Reliability</td><td>0</td>", "Overdue items</p>\n<p class=\"stat-value\">0</p>", "Verified closures this period</p>\n<p class=\"stat-value\">1</p>", "Review verification ownership for the Service Reliability queue."},
		}
		mustNot := [][]string{{"2026-11-29", "Service Reliability"}, {"2026-11-22", "Documentation", "Awaiting reviewer"}}
		for _, want := range must[i] {
			if !strings.Contains(string(html), want) {
				t.Errorf("%s missing %q", period, want)
			}
		}
		for _, stale := range mustNot[i] {
			if strings.Contains(string(html), stale) {
				t.Errorf("%s contains out-of-period data %q", period, stale)
			}
		}
	}
	if code, stdout, errs := do("check", models[1], rendered[0]); code != 3 || stdout != "" || errs == "" {
		t.Fatalf("period B accepted period A output: %d %q %q", code, stdout, errs)
	}

	data, err := os.ReadFile(filepath.Join(dir, "period-b.json"))
	if err != nil {
		t.Fatal(err)
	}
	for _, bad := range []struct{ name, key, value, reason string }{
		{"partial", "stats", "[]", "replace every stat exactly once"},
		{"stale-pin", "templateSHA256", "\"" + strings.Repeat("0", 64) + "\"", "does not match exact template bytes"},
	} {
		var payload map[string]json.RawMessage
		if err := json.Unmarshal(data, &payload); err != nil {
			t.Fatal(err)
		}
		payload[bad.key] = json.RawMessage(bad.value)
		mutated, err := json.Marshal(payload)
		if err != nil {
			t.Fatal(err)
		}
		path := filepath.Join(out, bad.name+".json")
		if err := os.WriteFile(path, mutated, 0600); err != nil {
			t.Fatal(err)
		}
		if code, stdout, errs := do("bind", template, path); code != 2 || stdout != "" || !strings.Contains(errs, bad.reason) {
			t.Errorf("%s: %d %q %q", bad.name, code, stdout, errs)
		}
	}
}
