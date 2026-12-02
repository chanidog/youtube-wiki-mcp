# opencode-integration Specification

## Purpose
Lets OpenCode discover and use the three MCP tools, with a skill that triggers on YouTube-video questions.

## Requirements

### Requirement: Register as MCP server
The system SHALL be registrable as a stdio MCP server in OpenCode with env-var-based credentials.

#### Scenario: Server listed
- **WHEN** `opencode mcp list` runs
- **THEN** the server appears connected

### Requirement: Expose three tools
The system SHALL expose `read_wiki_structure`, `read_wiki_contents`, and `ask_wiki_question` to OpenCode.

#### Scenario: Tools visible
- **WHEN** OpenCode loads tools
- **THEN** all three tools are available

### Requirement: Skill triggers on YouTube questions
The system SHALL provide a skill that activates when the user references a YouTube video or its wiki.

#### Scenario: Skill activates
- **WHEN** the user asks about a YouTube video
- **THEN** the skill instructs the agent to use the tools

### Requirement: Skill uses structure-first flow
The system SHALL instruct the agent to call `read_wiki_structure` before `ask_wiki_question`.

#### Scenario: Flow followed
- **WHEN** the skill is active
- **THEN** the agent orients via structure first, then asks focused questions
