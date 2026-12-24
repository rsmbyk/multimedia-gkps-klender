# Contracts: none

No external interface is added or changed. FR-001 keeps the existing
`GET /api/search/songs` contract (same payload, same filtering) on both database vendors;
only the dev-mode SQLite path stops erroring.
