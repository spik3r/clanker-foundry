// Package flowchart implements the flowchart/v1 authoring model.
package flowchart

import (
	"bytes"
	"encoding/json"
	"fmt"
	"math"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"unicode"
	"unicode/utf8"

	"github.com/spik3r/clanker-foundry/modeling/diagram/contract"
)

const (
	Format   = "diagram-json/v1"
	Profile  = "flowchart/v1"
	MaxLanes = 8
	MaxNodes = 64
	MaxFlows = 128
)

type Model struct {
	FormatVersion  string   `json:"formatVersion"`
	ProfileVersion string   `json:"profileVersion"`
	ID             string   `json:"id"`
	Title          string   `json:"title"`
	ChartType      string   `json:"chartType"`
	Theme          string   `json:"theme"`
	Palette        *Palette `json:"palette,omitempty"`
	Lanes          []Lane   `json:"lanes,omitempty"`
	Nodes          []Node   `json:"nodes"`
	Flows          []Flow   `json:"flows"`
}

// Palette contains optional six-digit hexadecimal colour overrides.
type Palette struct {
	Background     string `json:"background,omitempty"`
	Line           string `json:"line,omitempty"`
	Text           string `json:"text,omitempty"`
	ProcessFill    string `json:"processFill,omitempty"`
	ProcessStroke  string `json:"processStroke,omitempty"`
	DecisionFill   string `json:"decisionFill,omitempty"`
	DecisionStroke string `json:"decisionStroke,omitempty"`
	TerminalFill   string `json:"terminalFill,omitempty"`
	TerminalStroke string `json:"terminalStroke,omitempty"`
	DataFill       string `json:"dataFill,omitempty"`
	DataStroke     string `json:"dataStroke,omitempty"`
	LaneFill       string `json:"laneFill,omitempty"`
	LaneStroke     string `json:"laneStroke,omitempty"`
}

type Lane struct {
	ID    string `json:"id"`
	Label string `json:"label"`
}
type Node struct {
	ID    string `json:"id"`
	Kind  string `json:"kind"`
	Label string `json:"label"`
	Lane  string `json:"lane,omitempty"`
	Owner string `json:"owner,omitempty"`
}
type Flow struct {
	ID    string `json:"id"`
	From  string `json:"from"`
	To    string `json:"to"`
	Label string `json:"label,omitempty"`
	Style string `json:"style,omitempty"`
}

var (
	identifier = regexp.MustCompile(`^[A-Za-z][A-Za-z0-9_]{0,47}$`)
	color      = regexp.MustCompile(`^#[0-9A-Fa-f]{6}$`)
)

var strictSchema = contract.Schema{
	"model":   {Fields: map[string]string{"formatVersion": "", "profileVersion": "", "id": "", "title": "", "chartType": "", "theme": "", "palette": "palette", "lanes": "lanes", "nodes": "nodes", "flows": "flows"}},
	"palette": {Fields: map[string]string{"background": "", "line": "", "text": "", "processFill": "", "processStroke": "", "decisionFill": "", "decisionStroke": "", "terminalFill": "", "terminalStroke": "", "dataFill": "", "dataStroke": "", "laneFill": "", "laneStroke": ""}},
	"lanes":   {Array: true, Elem: "lane"}, "lane": {Fields: map[string]string{"id": "", "label": ""}},
	"nodes": {Array: true, Elem: "node"}, "node": {Fields: map[string]string{"id": "", "kind": "", "label": "", "lane": "", "owner": ""}},
	"flows": {Array: true, Elem: "flow"}, "flow": {Fields: map[string]string{"id": "", "from": "", "to": "", "label": "", "style": ""}},
}

func Decode(raw []byte) (Model, error) {
	if err := contract.StrictScan(raw, contract.MaxModelBytes, strictSchema); err != nil {
		return Model{}, err
	}
	var input struct {
		FormatVersion  string   `json:"formatVersion"`
		ProfileVersion string   `json:"profileVersion"`
		ID             string   `json:"id"`
		Title          string   `json:"title"`
		ChartType      string   `json:"chartType"`
		Theme          string   `json:"theme"`
		Palette        *Palette `json:"palette"`
		Lanes          []Lane   `json:"lanes"`
		Nodes          []Node   `json:"nodes"`
		Flows          []struct {
			ID    string  `json:"id"`
			From  string  `json:"from"`
			To    string  `json:"to"`
			Label *string `json:"label"`
			Style *string `json:"style"`
		} `json:"flows"`
	}
	d := json.NewDecoder(bytes.NewReader(raw))
	d.DisallowUnknownFields()
	if err := d.Decode(&input); err != nil {
		return Model{}, err
	}
	m := Model{FormatVersion: input.FormatVersion, ProfileVersion: input.ProfileVersion, ID: input.ID, Title: input.Title, ChartType: input.ChartType, Theme: input.Theme, Palette: input.Palette, Lanes: input.Lanes, Nodes: input.Nodes}
	for _, f := range input.Flows {
		if f.Label != nil && *f.Label == "" {
			return Model{}, fmt.Errorf("flow %q: label must not be empty when present", f.ID)
		}
		if f.Style != nil && *f.Style == "" {
			return Model{}, fmt.Errorf("flow %q: style must not be empty when present", f.ID)
		}
		fl := Flow{ID: f.ID, From: f.From, To: f.To}
		if f.Label != nil {
			fl.Label = *f.Label
		}
		if f.Style != nil {
			fl.Style = *f.Style
		}
		m.Flows = append(m.Flows, fl)
	}
	if err := m.Validate(); err != nil {
		return Model{}, err
	}
	return m.Normalize(), nil
}

func (m Model) Normalize() Model {
	n := m
	n.Lanes = append([]Lane(nil), m.Lanes...)
	n.Nodes = append([]Node(nil), m.Nodes...)
	n.Flows = append([]Flow(nil), m.Flows...)
	sort.Slice(n.Nodes, func(i, j int) bool { return n.Nodes[i].ID < n.Nodes[j].ID })
	sort.Slice(n.Flows, func(i, j int) bool { return n.Flows[i].ID < n.Flows[j].ID })
	if m.Palette != nil {
		p := *m.Palette
		n.Palette = &p
	}
	return n
}

func (m Model) Canonical() ([]byte, error) {
	b, err := encode(m, false)
	if err != nil {
		return nil, err
	}
	return bytes.TrimSuffix(b, []byte("\n")), nil
}

func validText(s, name string, maxBytes int) error {
	if !utf8.ValidString(s) || len(s) == 0 || len(s) > maxBytes || strings.TrimSpace(s) == "" {
		return fmt.Errorf("%s must be nonblank UTF-8 text of at most %d bytes", name, maxBytes)
	}
	for _, r := range s {
		if unicode.IsControl(r) || r == '\u2028' || r == '\u2029' || r == '\ufffe' || r == '\uffff' {
			return fmt.Errorf("%s contains a control or non-XML character", name)
		}
	}
	return nil
}

func (m Model) Validate() error {
	if m.FormatVersion != Format || m.ProfileVersion != Profile {
		return fmt.Errorf("unsupported format or profile")
	}
	if !identifier.MatchString(m.ID) {
		return fmt.Errorf("id must be an ASCII identifier")
	}
	if err := validText(m.Title, "title", 120); err != nil {
		return err
	}
	switch m.ChartType {
	case "basic", "swimlane", "workflow", "code":
	default:
		return fmt.Errorf("chartType must be basic, swimlane, workflow or code")
	}
	if m.Theme != "plain" && m.Theme != "themed" {
		return fmt.Errorf("theme must be plain or themed")
	}
	if m.Palette != nil {
		if m.Theme != "themed" {
			return fmt.Errorf("palette overrides require theme themed")
		}
		for _, item := range []struct{ name, value string }{{"background", m.Palette.Background}, {"line", m.Palette.Line}, {"text", m.Palette.Text}, {"processFill", m.Palette.ProcessFill}, {"processStroke", m.Palette.ProcessStroke}, {"decisionFill", m.Palette.DecisionFill}, {"decisionStroke", m.Palette.DecisionStroke}, {"terminalFill", m.Palette.TerminalFill}, {"terminalStroke", m.Palette.TerminalStroke}, {"dataFill", m.Palette.DataFill}, {"dataStroke", m.Palette.DataStroke}, {"laneFill", m.Palette.LaneFill}, {"laneStroke", m.Palette.LaneStroke}} {
			if item.value != "" && !color.MatchString(item.value) {
				return fmt.Errorf("palette.%s must be a six-digit hexadecimal colour", item.name)
			}
		}
	}
	if err := validateContrast(colorsFor(m), m.ChartType == "swimlane"); err != nil {
		return err
	}
	if m.ChartType == "swimlane" {
		if len(m.Lanes) < 1 || len(m.Lanes) > MaxLanes {
			return fmt.Errorf("swimlane charts require 1..%d lanes", MaxLanes)
		}
	} else if len(m.Lanes) != 0 {
		return fmt.Errorf("lanes are allowed only for swimlane charts")
	}
	ids := map[string]string{}
	claim := func(kind, id string) error {
		if !identifier.MatchString(id) {
			return fmt.Errorf("%s id %q must be an ASCII identifier", kind, id)
		}
		if prior, ok := ids[id]; ok {
			return fmt.Errorf("id %q is used by a %s and a %s", id, prior, kind)
		}
		ids[id] = kind
		return nil
	}
	lanes := map[string]bool{}
	for _, l := range m.Lanes {
		if err := claim("lane", l.ID); err != nil {
			return err
		}
		if err := validText(l.Label, "lane label", 120); err != nil {
			return err
		}
		if utf8.RuneCountInString(l.Label) > 48 {
			return fmt.Errorf("lane %q label must be at most 48 characters", l.ID)
		}
		lanes[l.ID] = true
	}
	if len(m.Nodes) < 2 || len(m.Nodes) > MaxNodes {
		return fmt.Errorf("nodes must contain 2..%d nodes", MaxNodes)
	}
	if len(m.Flows) < 1 || len(m.Flows) > MaxFlows {
		return fmt.Errorf("flows must contain 1..%d flows", MaxFlows)
	}
	kindByID := map[string]string{}
	starts, ends := 0, 0
	for _, n := range m.Nodes {
		if err := claim("node", n.ID); err != nil {
			return err
		}
		if err := validText(n.Label, "node label", 120); err != nil {
			return err
		}
		labelLimit := 60
		if m.ChartType == "workflow" {
			labelLimit = 40
		}
		if n.Kind == "decision" {
			labelLimit = 56
		}
		if n.Kind == "start" || n.Kind == "end" {
			labelLimit = 32
		}
		if n.Kind == "connector" && utf8.RuneCountInString(n.Label) > 4 {
			return fmt.Errorf("connector %q label must be at most 4 characters", n.ID)
		}
		if utf8.RuneCountInString(n.Label) > labelLimit {
			return fmt.Errorf("node %q label must be at most %d characters", n.ID, labelLimit)
		}
		switch n.Kind {
		case "start":
			starts++
		case "end":
			ends++
		case "process", "decision", "input", "output", "document", "data":
		case "predefined", "connector":
			if m.ChartType != "code" {
				return fmt.Errorf("node %q: %s is available only in code charts", n.ID, n.Kind)
			}
		default:
			return fmt.Errorf("node %q: unknown kind %q", n.ID, n.Kind)
		}
		if m.ChartType == "swimlane" {
			if !lanes[n.Lane] {
				return fmt.Errorf("node %q names unknown lane %q", n.ID, n.Lane)
			}
		} else if n.Lane != "" {
			return fmt.Errorf("node %q: lane is allowed only in swimlane charts", n.ID)
		}
		if n.Owner != "" {
			if m.ChartType != "workflow" {
				return fmt.Errorf("node %q: owner is available only in workflow charts", n.ID)
			}
			if n.Kind != "process" {
				return fmt.Errorf("node %q: owner labels are supported on process nodes only", n.ID)
			}
			if err := validText(n.Owner, "node owner", 48); err != nil {
				return err
			}
			if utf8.RuneCountInString(n.Owner) > 24 {
				return fmt.Errorf("node %q owner must be at most 24 characters", n.ID)
			}
		}
		kindByID[n.ID] = n.Kind
	}
	if starts != 1 {
		return fmt.Errorf("exactly one start node is required, found %d", starts)
	}
	if ends < 1 {
		return fmt.Errorf("at least one end node is required")
	}
	in := map[string]int{}
	out := map[string]int{}
	pairs := map[string]bool{}
	decisionLabels := map[string]map[string]bool{}
	for _, f := range m.Flows {
		if err := claim("flow", f.ID); err != nil {
			return err
		}
		if _, ok := kindByID[f.From]; !ok {
			return fmt.Errorf("flow %q names unknown source %q", f.ID, f.From)
		}
		if _, ok := kindByID[f.To]; !ok {
			return fmt.Errorf("flow %q names unknown target %q", f.ID, f.To)
		}
		if f.From == f.To {
			return fmt.Errorf("flow %q is a self-loop", f.ID)
		}
		pair := f.From + "\x00" + f.To
		if pairs[pair] {
			return fmt.Errorf("repeated flow from %q to %q", f.From, f.To)
		}
		pairs[pair] = true
		if f.Label != "" {
			if err := validText(f.Label, "flow label", 48); err != nil {
				return err
			}
			if utf8.RuneCountInString(f.Label) > 12 {
				return fmt.Errorf("flow %q label must be at most 12 characters", f.ID)
			}
		}
		if kindByID[f.From] == "decision" {
			if f.Label == "" {
				return fmt.Errorf("flow %q from decision %q requires an outcome label", f.ID, f.From)
			}
			if decisionLabels[f.From] == nil {
				decisionLabels[f.From] = map[string]bool{}
			}
			if decisionLabels[f.From][f.Label] {
				return fmt.Errorf("decision %q repeats outcome label %q", f.From, f.Label)
			}
			decisionLabels[f.From][f.Label] = true
		}
		if f.Style != "" && f.Style != "solid" && f.Style != "dotted" {
			return fmt.Errorf("flow %q style must be solid or dotted", f.ID)
		}
		in[f.To]++
		out[f.From]++
	}
	for _, n := range m.Nodes {
		switch n.Kind {
		case "start":
			if in[n.ID] != 0 || out[n.ID] != 1 {
				return fmt.Errorf("start %q must have no incoming and one outgoing flow", n.ID)
			}
		case "end":
			if in[n.ID] < 1 || out[n.ID] != 0 {
				return fmt.Errorf("end %q must have incoming and no outgoing flow", n.ID)
			}
		case "decision":
			if in[n.ID] < 1 || out[n.ID] < 2 {
				return fmt.Errorf("decision %q must have an incoming flow and at least two outgoing flows", n.ID)
			}
		case "connector":
			if in[n.ID] < 1 || out[n.ID] < 1 {
				return fmt.Errorf("connector %q must have incoming and outgoing flows", n.ID)
			}
		default:
			if in[n.ID] < 1 || out[n.ID] != 1 {
				return fmt.Errorf("node %q must have at least one incoming and one outgoing flow", n.ID)
			}
		}
	}
	adj := map[string][]string{}
	rev := map[string][]string{}
	for _, f := range m.Flows {
		adj[f.From] = append(adj[f.From], f.To)
		rev[f.To] = append(rev[f.To], f.From)
	}
	var start string
	for _, n := range m.Nodes {
		if n.Kind == "start" {
			start = n.ID
		}
	}
	seen := walk(start, adj)
	for id := range kindByID {
		if !seen[id] {
			return fmt.Errorf("node %q is unreachable from start", id)
		}
	}
	canEnd := map[string]bool{}
	for _, n := range m.Nodes {
		if n.Kind == "end" {
			for id := range walk(n.ID, rev) {
				canEnd[id] = true
			}
		}
	}
	for id := range kindByID {
		if !canEnd[id] {
			return fmt.Errorf("node %q cannot reach an end", id)
		}
	}
	return nil
}

func walk(start string, graph map[string][]string) map[string]bool {
	seen := map[string]bool{start: true}
	queue := []string{start}
	for len(queue) > 0 {
		id := queue[0]
		queue = queue[1:]
		for _, to := range graph[id] {
			if !seen[to] {
				seen[to] = true
				queue = append(queue, to)
			}
		}
	}
	return seen
}

func validateContrast(c colors, swimlane bool) error {
	for _, pair := range []struct{ name, text, fill string }{
		{"background", c.text, c.background}, {"process", c.text, c.processFill},
		{"decision", c.text, c.decisionFill}, {"terminal", c.text, c.terminalFill},
		{"data", c.text, c.dataFill}, {"lane", c.text, c.laneFill},
	} {
		ratio, err := contrastRatio(pair.text, pair.fill)
		if err != nil {
			return err
		}
		if ratio < 4.5 {
			return fmt.Errorf("theme text and %s fill contrast must be at least 4.5:1", pair.name)
		}
	}
	strokes := []struct{ name, line, fill string }{
		{"process", c.processStroke, c.processFill}, {"decision", c.decisionStroke, c.decisionFill},
		{"terminal", c.terminalStroke, c.terminalFill}, {"data", c.dataStroke, c.dataFill},
		{"lane", c.laneStroke, c.laneFill}, {"flow", c.line, c.background},
	}
	if swimlane {
		strokes = append(strokes, struct{ name, line, fill string }{"flow over lane", c.line, c.laneFill})
	}
	for _, pair := range strokes {
		ratio, err := contrastRatio(pair.line, pair.fill)
		if err != nil {
			return err
		}
		if ratio < 3 {
			return fmt.Errorf("theme %s stroke and fill contrast must be at least 3:1", pair.name)
		}
	}
	return nil
}

func contrastRatio(a, b string) (float64, error) {
	l1, err := relativeLuminance(a)
	if err != nil {
		return 0, err
	}
	l2, err := relativeLuminance(b)
	if err != nil {
		return 0, err
	}
	if l1 < l2 {
		l1, l2 = l2, l1
	}
	return (l1 + .05) / (l2 + .05), nil
}

func relativeLuminance(hex string) (float64, error) {
	rgb, err := strconv.ParseUint(strings.TrimPrefix(hex, "#"), 16, 32)
	if err != nil {
		return 0, fmt.Errorf("invalid colour %q", hex)
	}
	channels := []float64{float64((rgb>>16)&255) / 255, float64((rgb>>8)&255) / 255, float64(rgb&255) / 255}
	for i, c := range channels {
		if c <= .04045 {
			channels[i] = c / 12.92
		} else {
			channels[i] = math.Pow((c+.055)/1.055, 2.4)
		}
	}
	return .2126*channels[0] + .7152*channels[1] + .0722*channels[2], nil
}

func encode(m Model, indent bool) ([]byte, error) {
	var b bytes.Buffer
	e := json.NewEncoder(&b)
	e.SetEscapeHTML(false)
	if indent {
		e.SetIndent("", "  ")
	}
	if err := e.Encode(m.Normalize()); err != nil {
		return nil, err
	}
	return b.Bytes(), nil
}
