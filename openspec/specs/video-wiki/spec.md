# video-wiki Specification

## Purpose
Lets a user browse an indexed video as a structured wiki with a table of contents and per-topic pages carrying timestamp citations.

## Requirements

### Requirement: Generate a table of contents
The system SHALL generate a table of contents from a condensed transcript outline, including topic sections and a glossary.

#### Scenario: TOC produced
- **WHEN** wiki generation runs
- **THEN** the system produces a hierarchical TOC with topic sections and a glossary entry

### Requirement: Generate per-section pages
The system SHALL generate a Markdown page per TOC section, with claims citing timestamp deep links.

#### Scenario: Citations in pages
- **WHEN** a page is generated
- **THEN** the page contains deep links of the form watch?v=...&t=...

### Requirement: Serve wiki structure
The system SHALL serve the generated TOC via `read_wiki_structure`.

#### Scenario: Structure returned
- **WHEN** `read_wiki_structure` is called for an indexed video
- **THEN** the system returns the TOC

#### Scenario: Not yet generated
- **WHEN** the wiki is not yet generated
- **THEN** the system generates it on demand and returns the TOC

### Requirement: Serve wiki contents
The system SHALL serve generated pages via `read_wiki_contents`, optionally filtered by section.

#### Scenario: Full contents
- **WHEN** called without a section
- **THEN** the system returns all pages

#### Scenario: Single section
- **WHEN** called with a section name
- **THEN** the system returns only that page

### Requirement: Report generation progress
The system SHALL emit progress notifications during generation and return a status if still generating.

#### Scenario: In-progress status
- **WHEN** generation is not complete
- **THEN** the tool returns a clear "still generating" status rather than blocking indefinitely

### Requirement: Refresh on demand
The system SHALL regenerate the wiki when `refresh` is requested.

#### Scenario: Refresh regenerates
- **WHEN** `refresh` is true
- **THEN** the system regenerates the TOC and pages
