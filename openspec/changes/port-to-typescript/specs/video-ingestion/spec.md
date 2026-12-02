# Spec Delta

## MODIFIED Requirements

### Requirement: Fetch captions and metadata

The system SHALL fetch the video's captions with the `youtube-transcript` npm library using `lang: "en"` and the video title via YouTube oEmbed. It SHALL NOT require yt-dlp and SHALL NOT expose chapter metadata.

#### Scenario: Captions available

- **WHEN** captions exist for the video
- **THEN** the system retrieves timed caption segments and the title

#### Scenario: No captions available

- **WHEN** the video has no captions
- **THEN** the system returns a clear "no captions available" error and stores no index

#### Scenario: Unavailable or private video

- **WHEN** the video is private, deleted, or otherwise unavailable
- **THEN** the system returns a clear error and stores no index

### Requirement: Persist index in SQLite

The system SHALL store video metadata, timestamped chunks, and a lexical retrieval index in a local JSON file keyed by video ID. Embeddings SHALL be stored only when an embedding-capable provider is configured.

#### Scenario: Re-ingest is idempotent

- **WHEN** the same video is ingested twice
- **THEN** the system reuses the existing index instead of duplicating it

#### Scenario: No API key required

- **WHEN** no model API key is configured
- **THEN** ingestion still produces a searchable index
