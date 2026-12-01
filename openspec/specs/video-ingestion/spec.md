# video-ingestion Specification

## Purpose
Lets a user fetch, clean, chunk, and store a single YouTube video's captions so they can be searched and answered against.

## Requirements

### Requirement: Accept a YouTube video identifier
The system SHALL accept a YouTube video URL or bare video ID as input and normalize it to a canonical video ID.

#### Scenario: URL accepted
- **WHEN** a user provides a full YouTube watch URL
- **THEN** the system extracts the video ID and proceeds

#### Scenario: Bare ID accepted
- **WHEN** a user provides a bare 11-character video ID
- **THEN** the system accepts it directly

#### Scenario: Non-YouTube input rejected
- **WHEN** a user provides a non-YouTube URL or invalid identifier
- **THEN** the system rejects the request with a clear error and performs no fetch

### Requirement: Fetch captions and metadata
The system SHALL fetch the video's captions and metadata (title, duration, chapters) using yt-dlp.

#### Scenario: Captions available
- **WHEN** captions exist for the video
- **THEN** the system retrieves VTT captions and metadata

#### Scenario: No captions available
- **WHEN** the video has no captions
- **THEN** the system returns a clear "no captions available" error and stores no index

#### Scenario: Unavailable or private video
- **WHEN** the video is private, deleted, or otherwise unavailable
- **THEN** the system returns a clear error and stores no index

### Requirement: Clean auto-caption artifacts
The system SHALL remove rolling duplicate lines and formatting artifacts from auto-generated captions.

#### Scenario: Rolling captions deduplicated
- **WHEN** auto-generated VTT contains overlapping duplicate cues
- **THEN** the cleaned transcript contains each phrase once

### Requirement: Chunk with timestamps
The system SHALL merge cleaned captions into chunks of roughly 250-400 words, each carrying start time, end time, and a deep link.

#### Scenario: Chunk boundaries
- **WHEN** captions are chunked
- **THEN** each chunk has a start time, end time, and a watch URL with a timestamp parameter

### Requirement: Persist index in SQLite
The system SHALL store video metadata, chunks, and embeddings in a local SQLite database keyed by video ID.

#### Scenario: Re-ingest is idempotent
- **WHEN** the same video is ingested twice
- **THEN** the system reuses the existing index instead of duplicating it

### Requirement: Track ingestion state
The system SHALL track per-video state (new, fetching, indexed, failed) and prevent concurrent duplicate fetches.

#### Scenario: Concurrent ingest deduplicated
- **WHEN** two requests ingest the same video simultaneously
- **THEN** only one fetch proceeds and both observe the same final state
