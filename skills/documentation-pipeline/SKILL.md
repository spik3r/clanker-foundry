---
name: documentation-pipeline
description: Use when creating or maintaining practical reference, procedure or explanation pages from verified material, especially when the same content needs Markdown, blog HTML, Word or PDF. Skip for a one-off copy edit, a design specification or a publishing request by itself.
---

# Documentation pipeline

Turn source material into a versioned model for one reader role. Render the
model with [docgen](scripts/docgen.py). See the [model and command guide](README.md)
and copy the [starter](assets/model.json).

## Write for the reader's next task

1. Name the reader and the jobs they need to do. Identify what they know, what
   they need to act, and the questions they will ask while doing the job. If two
   roles have different jobs or prerequisites, give each role its own model.
2. Check the claims against the available code, product, procedures or owner
   guidance. Describe verified behaviour in the present tense. Keep planned
   behaviour in a labelled draft until it can be checked. Leave unresolved
   details in the author handoff so readers can distinguish them from instructions.
3. Put the entry point, essentials and next steps on the top page. Group one
   subject per section and label it with the reader's task, question or search
   term. Split long sections or deep outlines into linked child pages. Put
   history, rationale and background on child pages where they help the reader.
4. Pick the format for each chunk. Use a short statement for a fact, numbered
   steps for a sequence, bullets for peers and tables for comparable fields.
   Use a diagram for relationships or a chart for numeric patterns. Give a
   figure a text alternative and keep its editable source with the project.
5. Validate the model, render the requested outputs, and review them as the
   intended reader. Update the model or shared templates when the content or
   layout changes, then regenerate the outputs.

## Choose the page shape

- **Reference.** Lead with what the reader can look up. Use labelled groups,
  decision tables or a short index. Link to procedures for actions.
- **Procedure.** Open with the outcome and prerequisites. Give observable steps,
  a check for success, and a recovery path when a common failure warrants one.
- **Explanation.** Answer a specific how or why question. Use a figure when it
  makes relationships easier to see. Link the explanation from the reference.

The [Field Notes model](examples/field-notes.json) shows all three shapes.

## Review the draft

- Ask a representative reader to find an answer using the headings and links
  alone. Check that the first page answers the most common questions.
- Follow the steps, examples and recovery path against the actual product or
  workflow. Confirm inputs, permissions, state changes and success signals.
- Check that each chunk addresses one question and that each section earns its
  place for this audience. Keep repeated facts in one canonical page.
- Open the requested exports. Follow page links, check lists and tables, and
  inspect figure legibility, alternative text and page breaks.
- Keep the model, assets, and source references under review with the product.
  Record remaining gaps and any destination-specific handoff steps.

The relevance, chunking, labelling and presentation guidelines draw on the
[Information Mapping methodology](https://informationmapping.com/pages/information-mapping-methodology).
