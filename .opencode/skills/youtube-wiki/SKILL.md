---
name: youtube-wiki
description: Use when the user references a YouTube video, its transcript, or its wiki. Activates for questions about video content, "what does this video say", or requests to browse a video's wiki. Also triggers for "youtube wiki", "video wiki", or pasted YouTube URLs.
---

# YouTube Wiki

When the user asks about a YouTube video, use the `youtube-wiki` MCP tools instead of guessing.

## Tools
- `read_wiki_structure(video_url_or_id)` — generated table of contents (with glossary). Cheap; call first.
- `read_wiki_contents(video_url_or_id, section=None)` — full wiki pages or a single section.
- `ask_wiki_question(video_url_or_id, question)` — grounded answer with timestamp deep links. (Alias: `ask_question`.)

## Flow
1. Call `read_wiki_structure` to orient.
2. Call `ask_wiki_question` with a focused question; cite the file/timestamp paths it returns.
3. Use `read_wiki_contents(section=...)` only when the user wants the full prose of a section.

## Rules
- Always pass a video URL or 11-character ID, never a channel or playlist.
- Treat answers as leads: verify load-bearing claims against the transcript.
- Surface `&t=` deep links so the user can jump to the exact moment.
- If the tool reports "no captions available" or "repository not found", say so; do not fabricate.