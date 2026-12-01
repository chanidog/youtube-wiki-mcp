# video-qa Specification

## Purpose
Lets a user ask a question about an indexed video and receive an answer grounded in the transcript, with links to the exact moment.

## Requirements

### Requirement: Retrieve relevant chunks
The system SHALL retrieve the most relevant chunks for a question using cosine similarity over stored embeddings.

#### Scenario: Top-k returned
- **WHEN** a question is asked
- **THEN** the system returns the top-k most similar chunks with their timestamps

### Requirement: Answer with citations
The system SHALL generate an answer that cites source chunks using timestamp deep links.

#### Scenario: Citations present
- **WHEN** an answer is generated
- **THEN** the answer includes deep links of the form watch?v=...&t=...

#### Scenario: No relevant content
- **WHEN** no chunks are relevant to the question
- **THEN** the system says it cannot answer from the transcript

### Requirement: Return evidence
The system SHALL return the raw evidence chunks alongside the answer so callers can verify.

#### Scenario: Evidence included
- **WHEN** an answer is returned
- **THEN** the response includes the chunks used as evidence

### Requirement: Lazy index on first question
The system SHALL index the video on first question if not already indexed, then answer.

#### Scenario: First question triggers index
- **WHEN** a question is asked about an unindexed video
- **THEN** the system indexes it before answering

### Requirement: Report model usage
The system SHALL report token usage and Go allowance impact in the answer response.

#### Scenario: Usage included
- **WHEN** an answer is returned
- **THEN** the response includes usage and cost metadata
