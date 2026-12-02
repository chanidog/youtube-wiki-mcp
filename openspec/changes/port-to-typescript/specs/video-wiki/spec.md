# Spec Delta

## MODIFIED Requirements

### Requirement: Generate a table of contents

The system SHALL generate a table of contents and per-section pages with the configured model. By default the entire wiki SHALL be generated in a single model call returning structured JSON, to respect the keyless endpoint's rate limit. The TOC SHALL include topic sections and a glossary.

#### Scenario: TOC produced

- **WHEN** wiki generation runs
- **THEN** the system produces a hierarchical TOC with topic sections and a glossary entry

#### Scenario: Single call by default

- **WHEN** the keyless public endpoint is used
- **THEN** the wiki is generated with one model call rather than a fan-out

### Requirement: Generate per-section pages

The system SHALL generate a Markdown page per TOC section, with claims citing timestamp deep links.

#### Scenario: Citations in pages

- **WHEN** a page is generated
- **THEN** the page contains deep links of the form watch?v=...&t=...
