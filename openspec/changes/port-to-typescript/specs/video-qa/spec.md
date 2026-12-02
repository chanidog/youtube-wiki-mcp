# Spec Delta

## MODIFIED Requirements

### Requirement: Retrieve relevant chunks

The system SHALL retrieve the most relevant chunks for a question using BM25 ranking over chunk text by default. When an embedding-capable provider is configured, cosine similarity MAY be used instead.

#### Scenario: Top-k returned

- **WHEN** a question is asked
- **THEN** the system returns the top-k most similar chunks with their timestamps

#### Scenario: No API key required

- **WHEN** no model API key is configured
- **THEN** retrieval still returns ranked chunks via BM25

### Requirement: Answer with citations

The system SHALL generate an answer with the configured model that cites source chunks using timestamp deep links. The default model SHALL be a keyless public endpoint.

#### Scenario: Citations present

- **WHEN** an answer is generated
- **THEN** the answer includes deep links of the form watch?v=...&t=...

#### Scenario: No relevant content

- **WHEN** no chunks are relevant to the question
- **THEN** the system says it cannot answer from the transcript

### Requirement: Report model usage

The system SHALL report token usage from the configured model response in the answer response.

#### Scenario: Usage included

- **WHEN** an answer is returned
- **THEN** the response includes usage metadata from the model response
