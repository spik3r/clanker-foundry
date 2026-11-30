// Package securityreport renders reviewed reports as Word, Markdown and PDF.
package securityreport

import (
	"encoding/json"
	"fmt"
	"regexp"
	"strings"
	"unicode"

	"github.com/spik3r/clanker-foundry/modeling/diagram/contract"
)

const Profile = "security-report/v1"

const (
	diagramFormat = "diagram-json/v1"
	maxRows       = 80
	maxText       = 1200
	maxCell       = 240
)

type model struct {
	FormatVersion  string    `json:"formatVersion"`
	ProfileVersion string    `json:"profileVersion"`
	ID             string    `json:"id"`
	Title          string    `json:"title"`
	Progress       *progress `json:"progress,omitempty"`
	Finding        *finding  `json:"finding,omitempty"`
}

type progress struct {
	Period            string     `json:"period"`
	Scope             string     `json:"scope"`
	PreparedBy        string     `json:"preparedBy"`
	Status            string     `json:"status"`
	Summary           string     `json:"summary"`
	PreviousPeriod    string     `json:"previousPeriod,omitempty"`
	SnapshotNote      string     `json:"snapshotNote,omitempty"`
	Measures          []measure  `json:"measures"`
	Priorities        []priority `json:"priorities,omitempty"`
	RisksAndDecisions []string   `json:"risksAndDecisions,omitempty"`
	Sources           []string   `json:"sources"`
}

type measure struct {
	Name       string `json:"name"`
	Current    *int64 `json:"current,omitempty"`
	Previous   *int64 `json:"previous,omitempty"`
	Comparable bool   `json:"comparable,omitempty"`
}

type priority struct {
	Item   string `json:"item"`
	Status string `json:"status"`
	Owner  string `json:"owner"`
	Due    string `json:"due"`
}

type finding struct {
	Record         string     `json:"record"`
	Status         string     `json:"status"`
	Severity       string     `json:"severity"`
	AffectedScope  string     `json:"affectedScope"`
	ObservedOn     string     `json:"observedOn"`
	Summary        string     `json:"summary"`
	Expected       string     `json:"expected"`
	Observed       string     `json:"observed"`
	Evidence       []evidence `json:"evidence"`
	Confirmed      string     `json:"confirmed"`
	Potential      string     `json:"potential,omitempty"`
	Unknown        string     `json:"unknown,omitempty"`
	SeverityBasis  string     `json:"severityBasis,omitempty"`
	RecommendedFix string     `json:"recommendedFix"`
	FixAcceptance  string     `json:"fixAcceptance"`
	OwnerAndTarget string     `json:"ownerAndTarget,omitempty"`
}

type evidence struct {
	ID          string `json:"id"`
	Observation string `json:"observation"`
	Reference   string `json:"reference"`
}

var identifier = regexp.MustCompile("^[A-Za-z][A-Za-z0-9_-]{0,47}$")

var schema = contract.Schema{
	"model": {Fields: map[string]string{
		"formatVersion": "", "profileVersion": "", "id": "", "title": "",
		"progress": "progress", "finding": "finding",
	}},
	"progress": {Fields: map[string]string{
		"period": "", "scope": "", "preparedBy": "", "status": "", "summary": "",
		"previousPeriod": "", "snapshotNote": "", "measures": "measures",
		"priorities": "priorities", "risksAndDecisions": "strings", "sources": "strings",
	}},
	"measures":   {Array: true, Elem: "measure"},
	"measure":    {Fields: map[string]string{"name": "", "current": "", "previous": "", "comparable": ""}},
	"priorities": {Array: true, Elem: "priority"},
	"priority":   {Fields: map[string]string{"item": "", "status": "", "owner": "", "due": ""}},
	"strings":    {Array: true},
	"finding": {Fields: map[string]string{
		"record": "", "status": "", "severity": "", "affectedScope": "", "observedOn": "",
		"summary": "", "expected": "", "observed": "", "evidence": "evidenceRows",
		"confirmed": "", "potential": "", "unknown": "", "severityBasis": "",
		"recommendedFix": "", "fixAcceptance": "", "ownerAndTarget": "",
	}},
	"evidenceRows": {Array: true, Elem: "evidence"},
	"evidence":     {Fields: map[string]string{"id": "", "observation": "", "reference": ""}},
}

type Profiler struct{}

func (Profiler) ID() string { return Profile }

func (Profiler) Generate(raw []byte, _ contract.Generator) (contract.Generated, error) {
	m, err := decode(raw)
	if err != nil {
		return contract.Generated{}, contract.ModelError{Err: err}
	}
	d := m.document()
	pdf, err := renderPDF(d)
	if err != nil {
		return contract.Generated{}, err
	}
	word, err := renderWord(d)
	if err != nil {
		return contract.Generated{}, err
	}
	canonical, err := json.Marshal(m)
	if err != nil {
		return contract.Generated{}, err
	}
	pretty, err := json.MarshalIndent(m, "", "  ")
	if err != nil {
		return contract.Generated{}, err
	}
	return contract.Generated{
		Canonical: canonical,
		Files: map[string][]byte{
			"model.json":  append(pretty, '\n'),
			"report.docx": word,
			"report.md":   renderMarkdown(d),
			"report.pdf":  pdf,
		},
	}, nil
}

func decode(raw []byte) (model, error) {
	var m model
	if err := contract.StrictScan(raw, contract.MaxModelBytes, schema); err != nil {
		return m, err
	}
	if err := json.Unmarshal(raw, &m); err != nil {
		return m, err
	}
	if m.FormatVersion != diagramFormat || m.ProfileVersion != Profile {
		return m, fmt.Errorf("expected formatVersion %s and profileVersion %s", diagramFormat, Profile)
	}
	if !identifier.MatchString(m.ID) {
		return m, fmt.Errorf("id must start with a letter and contain up to 48 letters, digits, underscores or hyphens")
	}
	if (m.Progress == nil) == (m.Finding == nil) {
		return m, fmt.Errorf("provide exactly one of progress or finding")
	}
	if err := fields(160, "title", m.Title); err != nil {
		return m, err
	}
	if m.Progress != nil {
		return m, m.Progress.validate()
	}
	return m, m.Finding.validate()
}

func (p progress) validate() error {
	if err := fields(maxCell, "period", p.Period, "scope", p.Scope, "preparedBy", p.PreparedBy, "status", p.Status); err != nil {
		return err
	}
	if err := fields(maxText, "summary", p.Summary); err != nil {
		return err
	}
	if err := optionalFields(maxCell, "previousPeriod", p.PreviousPeriod); err != nil {
		return err
	}
	if err := optionalFields(maxText, "snapshotNote", p.SnapshotNote); err != nil {
		return err
	}
	if len(p.Measures) == 0 || len(p.Measures) > maxRows || len(p.Priorities) > maxRows {
		return fmt.Errorf("provide 1–%d measures and at most %d priorities", maxRows, maxRows)
	}
	seen := make(map[string]bool)
	for i, m := range p.Measures {
		if err := fields(maxCell, "name", m.Name); err != nil {
			return fmt.Errorf("measures[%d]: %w", i, err)
		}
		if seen[m.Name] {
			return fmt.Errorf("measures[%d]: duplicate measure name", i)
		}
		seen[m.Name] = true
		if (m.Current != nil && *m.Current < 0) || (m.Previous != nil && *m.Previous < 0) {
			return fmt.Errorf("measures[%d]: counts must be nonnegative integers", i)
		}
		if p.PreviousPeriod == "" && (m.Previous != nil || m.Comparable) {
			return fmt.Errorf("measures[%d]: previous counts and comparisons require previousPeriod", i)
		}
	}
	for i, row := range p.Priorities {
		if err := fields(maxCell, "item", row.Item, "status", row.Status); err != nil {
			return fmt.Errorf("priorities[%d]: %w", i, err)
		}
		if err := fields(60, "owner", row.Owner, "due", row.Due); err != nil {
			return fmt.Errorf("priorities[%d]: %w", i, err)
		}
	}
	if err := textList("risksAndDecisions", p.RisksAndDecisions, 0); err != nil {
		return err
	}
	return textList("sources", p.Sources, 1)
}

func (f finding) validate() error {
	if err := fields(maxCell, "record", f.Record, "status", f.Status, "severity", f.Severity,
		"affectedScope", f.AffectedScope, "observedOn", f.ObservedOn); err != nil {
		return err
	}
	if err := fields(maxText, "summary", f.Summary, "expected", f.Expected, "observed", f.Observed,
		"confirmed", f.Confirmed, "recommendedFix", f.RecommendedFix, "fixAcceptance", f.FixAcceptance); err != nil {
		return err
	}
	if err := optionalFields(maxText, "potential", f.Potential, "unknown", f.Unknown, "severityBasis", f.SeverityBasis,
		"ownerAndTarget", f.OwnerAndTarget); err != nil {
		return err
	}
	if len(f.Evidence) == 0 || len(f.Evidence) > maxRows {
		return fmt.Errorf("provide 1–%d evidence entries", maxRows)
	}
	seen := make(map[string]bool)
	for i, row := range f.Evidence {
		if err := fields(24, "id", row.ID); err != nil {
			return fmt.Errorf("evidence[%d]: %w", i, err)
		}
		if err := fields(maxCell, "observation", row.Observation, "reference", row.Reference); err != nil {
			return fmt.Errorf("evidence[%d]: %w", i, err)
		}
		if seen[row.ID] {
			return fmt.Errorf("evidence[%d]: duplicate evidence id", i)
		}
		seen[row.ID] = true
	}
	return nil
}

func fields(max int, pairs ...string) error {
	for i := 0; i < len(pairs); i += 2 {
		if err := field(pairs[i], pairs[i+1], max); err != nil {
			return err
		}
	}
	return nil
}

func optionalFields(max int, pairs ...string) error {
	for i := 0; i < len(pairs); i += 2 {
		if pairs[i+1] != "" {
			if err := field(pairs[i], pairs[i+1], max); err != nil {
				return err
			}
		}
	}
	return nil
}

func field(name, value string, max int) error {
	if value == "" || strings.TrimSpace(value) != value || len([]rune(value)) > max {
		return fmt.Errorf("%s must contain 1–%d characters without surrounding whitespace", name, max)
	}
	for _, r := range value {
		if !unicode.IsPrint(r) {
			return fmt.Errorf("%s must contain printable single-line text", name)
		}
	}
	return nil
}

func textList(name string, list []string, min int) error {
	if len(list) < min || len(list) > maxRows {
		return fmt.Errorf("%s must contain %d–%d entries", name, min, maxRows)
	}
	for i, value := range list {
		if err := field(fmt.Sprintf("%s[%d]", name, i), value, maxText); err != nil {
			return err
		}
	}
	return nil
}
