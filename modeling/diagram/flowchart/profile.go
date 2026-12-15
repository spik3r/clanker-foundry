// Package flowchart implements flowchart/v1 as an SVG-only profile. It does
// not claim BPMN semantics or emit BPMN XML.
package flowchart

import (
	"github.com/spik3r/clanker-foundry/modeling/diagram/contract"
	"github.com/spik3r/clanker-foundry/modeling/diagram/process"
)

const (
	FileSVG   = "diagram.svg"
	FileModel = "model.json"
)

type Profiler struct{}

func (Profiler) ID() string { return Profile }
func (Profiler) Generate(raw []byte, g contract.Generator) (contract.Generated, error) {
	m, err := Decode(raw)
	if err != nil {
		return contract.Generated{}, contract.ModelError{Err: err}
	}
	canonical, err := m.Canonical()
	if err != nil {
		return contract.Generated{}, err
	}
	pretty, err := encode(m, true)
	if err != nil {
		return contract.Generated{}, err
	}
	return contract.Generated{Canonical: canonical, Files: map[string][]byte{FileSVG: renderSVG(m, g), FileModel: pretty}}, nil
}

func processModel(m Model) process.Model {
	lanes := m.Lanes
	if len(lanes) == 0 {
		lanes = []Lane{{ID: "Flow", Label: "Flow"}}
	}
	p := process.Model{FormatVersion: process.Format, ProfileVersion: process.Profile, ID: m.ID, Title: m.Title}
	for _, l := range lanes {
		p.Lanes = append(p.Lanes, process.Lane{ID: l.ID, Label: l.Label})
	}
	for _, n := range m.Nodes {
		kind := process.KindTask
		switch n.Kind {
		case "start":
			kind = process.KindStart
		case "end":
			kind = process.KindEnd
		case "decision":
			kind = process.KindExclusive
		}
		lane := n.Lane
		if lane == "" {
			lane = "Flow"
		}
		p.Nodes = append(p.Nodes, process.Node{ID: n.ID, Kind: kind, Label: n.Label, Lane: lane})
	}
	for _, f := range m.Flows {
		p.Flows = append(p.Flows, process.Flow{ID: f.ID, From: f.From, To: f.To, Label: f.Label})
	}
	return p.Normalize()
}
