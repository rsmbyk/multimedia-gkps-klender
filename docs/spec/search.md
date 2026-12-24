# search

**capability**: `search`
**last folded**: 2026-12-19
**slices**: `307-red-suite-cleanup`

The song-verse search endpoint used by the dock, the projector and the operator's Find.

### R1 — Phrase search answers on every supported database vendor

The song-search endpoint SHALL keep ranked phrase full-text search on PostgreSQL. On every other
database vendor it SHALL answer the same query shape with a case-insensitive substring match on
the lyric, ordered by verse ID, and SHALL NOT raise a vendor-specific database error. Filtering
out deleted songs, deleted books and deleted verses SHALL hold on both vendors.

**Given** SQLite dev mode **when** `GET /api/search/songs?q=alpha bravo charlie` runs **then** the
endpoint answers 200 with only active verses whose lyric contains that phrase, ordered by ID.

**Given** PostgreSQL **when** the same request runs **then** phrase full-text ranking is unchanged.

_Source: slice 307 (FR-001), `multimedia/api/search/views.py`, `multimedia/api/search/tests.py`._
