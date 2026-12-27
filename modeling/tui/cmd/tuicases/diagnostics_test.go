package main

import (
	"os"
	"strings"
	"testing"
)

func TestRecordKeyDiagnostics(t *testing.T) {
	raw, err := os.ReadFile(browserCases)
	if err != nil {
		t.Fatal(err)
	}
	const original = `{"ID": "a", "Name": "Alpha", "Description": "First record", "Status": "ready"}`
	const prefix = "tuicases: cases: records.Main[0] "
	const fields = `must have exactly the fields ["Description" "ID" "Name" "Status"], has `
	const quoted = `["Description" "ID" "vendor.\"label\""]`
	long := strings.Repeat("x", 4097)
	for _, tc := range []struct{ name, record, want string }{
		{"joined", `{"ID":"a","Name,Status":"Alpha,ready","Description":"d"}`, fields + `["Description" "ID" "Name,Status"]`},
		{"quote", `{"ID":"a","Description":"d","vendor.\"label\"":"v"}`, fields + quoted},
		{"reordered", `{"vendor.\"label\"":"v","Description":"d","ID":"a"}`, fields + quoted},
		{"newline", `{"vendor.\"label\"\ncontinued":"` + long + `"}`, `field "vendor.\"label\"\ncontinued" must be at most 4096 UTF-8 bytes`},
		{"multiple oversized", `{"Z":"` + long + `","A":"` + long + `"}`, `field "A" must be at most 4096 UTF-8 bytes`},
	} {
		t.Run(tc.name, func(t *testing.T) {
			input := strings.Replace(string(raw), original, tc.record, 1)
			if input == string(raw) {
				t.Fatal("missing example record")
			}
			path := write(t, "cases.json", input)
			for _, verb := range []string{"validate", "check"} {
				code, out, diag := invoke(verb, browserModel, path)
				if code != 2 || out != "" || diag != prefix+tc.want+"\n" {
					t.Errorf("%s: exit %d, stdout %q, stderr %q", verb, code, out, diag)
				}
			}
		})
	}
}
