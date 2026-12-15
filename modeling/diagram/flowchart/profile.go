// Package flowchart implements flowchart/v1 as an SVG-only profile. It does
// not claim BPMN semantics or emit BPMN XML.
package flowchart

import (
	"github.com/spik3r/clanker-foundry/modeling/diagram/contract"
)

const (
	FileSVG   = "diagram.svg"
	FileModel = "model.json"
)

type Profiler struct{}

func (Profiler) ID() string { return Profile }
func (Profiler) Generate(raw []byte, _ contract.Generator) (contract.Generated, error) {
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
	layout, err := arrange(m)
	if err != nil {
		return contract.Generated{}, err
	}
	return contract.Generated{Canonical: canonical, Files: map[string][]byte{FileSVG: renderSVG(m, layout), FileModel: pretty}}, nil
}
